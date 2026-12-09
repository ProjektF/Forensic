//! Local authenticated core proof-of-concept. Not production-grade isolation.
use rand::{rngs::OsRng, RngCore};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{collections::HashMap, env, fs, io::{BufRead, BufReader, Write}, net::{IpAddr, Ipv4Addr, SocketAddr, TcpListener, TcpStream}, path::{Path, PathBuf}, sync::{Arc, Mutex}, time::{Duration, Instant}};
use subtle::ConstantTimeEq;

#[derive(Deserialize)]
struct Request { token: String, operation: String, #[serde(default)] args: Value }
#[derive(Serialize)]
struct Response { ok: bool, data: Value, error: Option<String> }
fn success(data: Value) -> Response { Response { ok: true, data, error: None } }
fn failure(msg: &str) -> Response { Response { ok: false, data: Value::Null, error: Some(msg.to_string()) } }

struct State { token: String, root: PathBuf, cases: HashMap<u64, String>, next_id: u64, started: Instant, role: String }
fn authorized(a: &str, b: &str) -> bool { a.as_bytes().ct_eq(b.as_bytes()).into() }
fn sha256_file(path: &Path) -> std::io::Result<String> {
    let mut f = fs::File::open(path)?;
    let mut hash = Sha256::new();
    std::io::copy(&mut f, &mut HashWriter(&mut hash))?;
    Ok(hex::encode(hash.finalize()))
}
struct HashWriter<'a>(&'a mut Sha256);
impl Write for HashWriter<'_> {
    fn write(&mut self, buf: &[u8]) -> std::io::Result<usize> { self.0.update(buf); Ok(buf.len()) }
    fn flush(&mut self) -> std::io::Result<()> { Ok(()) }
}
fn permitted(role: &str, operation: &str) -> bool {
    match operation {
        "health" => true,
        "case.list" => matches!(role, "viewer" | "analyst" | "case_manager" | "administrator"),
        "case.create" => matches!(role, "case_manager" | "administrator"),
        "evidence.hash" => matches!(role, "analyst" | "case_manager" | "administrator"),
        _ => false,
    }
}
fn process(req: Request, state: &mut State) -> Response {
    if !authorized(&req.token, &state.token) { return failure("unauthorized"); }
    if !permitted(&state.role, &req.operation) { return failure("permission denied"); }
    match req.operation.as_str() {
        "health" => success(json!({"service":"ATWI Secure Core","version":"0.1.0","uptime_seconds":state.started.elapsed().as_secs()})),
        "case.list" => success(json!({"cases":state.cases.iter().map(|(id,name)| json!({"id":id,"name":name})).collect::<Vec<_>>()})),
        "case.create" => {
            let name = req.args.get("name").and_then(Value::as_str).unwrap_or("").trim();
            if name.is_empty() || name.len() > 120 { return failure("invalid case name"); }
            let id = state.next_id;
            let path = state.root.join("cases.json");
            let mut updated = state.cases.clone(); updated.insert(id, name.to_owned());
            let data = json!({"next_id":id+1,"cases":updated});
            let tmp = state.root.join("cases.tmp");
            if fs::write(&tmp, data.to_string()).and_then(|_|fs::rename(&tmp,&path)).is_err() { return failure("storage error"); }
            state.cases = updated; state.next_id += 1;
            success(json!({"id":id,"name":name}))
        },
        "evidence.hash" => {
            // Only paths below the operator-configured import directory are allowed.
            let name = req.args.get("filename").and_then(Value::as_str).unwrap_or("");
            if name.is_empty() || name.contains('/') || name.contains('\\') || name == "." || name == ".." { return failure("invalid filename"); }
            let import = state.root.join("imports");
            let canonical_root = match fs::canonicalize(&import) { Ok(x)=>x,Err(_)=>return failure("import directory missing") };
            let path = match fs::canonicalize(import.join(name)) { Ok(x)=>x,Err(_)=>return failure("file unavailable") };
            if !path.starts_with(&canonical_root) || !path.is_file() { return failure("file outside import directory"); }
            match sha256_file(&path) { Ok(hash)=>success(json!({"filename":name,"sha256":hash})),Err(_)=>failure("hash failed") }
        },
        _ => failure("unknown operation")
    }
}
fn handle(stream: TcpStream, shared: Arc<Mutex<State>>) {
    let _ = stream.set_read_timeout(Some(Duration::from_secs(10)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));
    let reader_stream = match stream.try_clone() { Ok(x)=>x,Err(_)=>return };
    let mut reader = BufReader::new(reader_stream);
    let mut writer = stream;
    // Single bounded JSON request per connection; no HTTP, no remote listener.
    let mut line = Vec::new();
    match reader.read_until(b'\n', &mut line) {
        Ok(n) if n > 0 && n <= 65536 && line.ends_with(b"\n") => {},
        _ => { let _=writer.write_all(b"{\"ok\":false,\"data\":null,\"error\":\"invalid request\"}\n"); return; }
    }
    let response = match serde_json::from_slice::<Request>(&line) {
        Ok(req) => match shared.lock() { Ok(mut state)=>process(req,&mut state),Err(_)=>failure("state unavailable") },
        Err(_)=>failure("invalid json")
    };
    if let Ok(mut data) = serde_json::to_vec(&response) { data.push(b'\n'); let _=writer.write_all(&data); }
}
fn main() -> std::io::Result<()> {
    let root = PathBuf::from(env::var("ATWI_DATA_DIR").unwrap_or_else(|_|"./atwi-core-data".into()));
    fs::create_dir_all(root.join("imports"))?;
    let mut bytes = [0u8;32]; OsRng.fill_bytes(&mut bytes);
    let token = hex::encode(bytes);
    let state_file = root.join("cases.json");
    let (cases,next_id) = match fs::read_to_string(state_file) {
        Ok(s) => {
            let v:Value=serde_json::from_str(&s).unwrap_or(Value::Null);
            let map=serde_json::from_value(v.get("cases").cloned().unwrap_or(Value::Null)).unwrap_or_default();
            (map,v.get("next_id").and_then(Value::as_u64).unwrap_or(1))
        }, Err(_)=>(HashMap::new(),1)
    };
    let shared = Arc::new(Mutex::new(State { token:token.clone(),root,cases,next_id,started:Instant::now(),role:"case_manager".into() }));
    let listener = TcpListener::bind(SocketAddr::new(IpAddr::V4(Ipv4Addr::LOCALHOST),0))?;
    let port = listener.local_addr()?.port();
    // Parent GUI receives the token through the process pipe, not argv or environment.
    println!("{}",json!({"port":port,"token":token}));
    std::io::stdout().flush()?;
    for connection in listener.incoming() { if let Ok(stream)=connection { handle(stream,Arc::clone(&shared)); } }
    Ok(())
}
#[cfg(test)]
mod tests {
 use super::*;
 #[test] fn token_match() { assert!(authorized("a","a")); assert!(!authorized("a","b")); }
 #[test] fn rejects_unauthorized() {
  let mut state=State { token:"secret".into(),root:PathBuf::new(),cases:HashMap::new(),next_id:1,started:Instant::now(),role:"viewer".into() };
  let req=Request { token:"wrong".into(),operation:"case.list".into(),args:Value::Null };
  assert!(!process(req,&mut state).ok);
 }
}
