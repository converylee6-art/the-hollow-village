use mlua::prelude::*;
use std::fs;
fn main() -> LuaResult<()> {
    let lua = Lua::new();
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut src = String::new();
    for a in &args { src.push_str(&fs::read_to_string(a).expect("read")); src.push('\n'); }
    match lua.load(&src).set_name("builder").exec() {
        Ok(_) => { println!("LUAU RUN OK"); Ok(()) }
        Err(e) => { println!("LUAU RUN ERROR: {}", e); std::process::exit(2) }
    }
}
