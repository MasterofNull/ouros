#![allow(clippy::missing_errors_doc)]
use std::{collections::BTreeMap, fs, io::Write, path::Path};
type Result<T> = std::result::Result<T, String>;
macro_rules! labels {($name:ident {$($v:ident=>$s:literal),+})=>{
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub enum $name {$($v),+}
impl $name {
fn parse(s:&str)->Result<Self>{match s {$($s=>Ok(Self::$v),)+ _=>Err(format!("invalid {}: {s}",stringify!($name)))}}
fn label(self)-> &'static str {match self {$(Self::$v=>$s),+}}
}
}}
labels!(Status{Open=>"open",InProgress=>"in_progress",Closed=>"closed",VerifiedLive=>"verified_live"});
labels!(Lane{VmVerifiable=>"vm-verifiable",HostHardware=>"host-hardware"});
use Status::{Closed, InProgress, Open, VerifiedLive};
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Ticket {
    pub id: String,
    pub title: String,
    pub status: Status,
    pub lane: Lane,
    pub owned_paths: Vec<String>,
    pub blocks: Vec<String>,
    pub parent: Option<String>,
    pub discovered_from: Option<String>,
    pub acceptance_cmd: Option<String>,
    pub gherkin_ref: Option<String>,
    pub pr_ref: Option<String>,
}
fn quote(s: &str) -> String {
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            c if c.is_control() => out.push_str(&format!("\\u{:04x}", c as u32)),
            _ => out.push(c),
        }
    }
    out.push('"');
    out
}
fn array(a: &[String]) -> String {
    format!(
        "[{}]",
        a.iter().map(|s| quote(s)).collect::<Vec<_>>().join(",")
    )
}
fn optional(s: Option<&str>) -> String {
    s.map_or_else(|| "null".into(), quote)
}
impl Ticket {
    #[must_use]
    pub fn json(&self) -> String {
        format!(
            r#"{{"id":{},"title":{},"status":{},"lane":{},"owned_paths":{},"blocks":{},"parent":{},"discovered_from":{},"acceptance_cmd":{},"gherkin_ref":{},"pr_ref":{}}}"#,
            quote(&self.id),
            quote(&self.title),
            quote(self.status.label()),
            quote(self.lane.label()),
            array(&self.owned_paths),
            array(&self.blocks),
            optional(self.parent.as_deref()),
            optional(self.discovered_from.as_deref()),
            optional(self.acceptance_cmd.as_deref()),
            optional(self.gherkin_ref.as_deref()),
            optional(self.pr_ref.as_deref())
        )
    }
}
const BAD: &str = "invalid ticket JSON";
fn take(s: &mut &str, p: &str) -> bool {
    *s = s.trim_start();
    if let Some(rest) = s.strip_prefix(p) {
        *s = rest;
        true
    } else {
        false
    }
}
fn string(s: &mut &str) -> Result<String> {
    if !take(s, "\"") {
        return Err(BAD.into());
    }
    let mut out = String::new();
    while let Some(c) = s.chars().next() {
        *s = &s[c.len_utf8()..];
        match c {
            '"' => return Ok(out),
            '\\' => {
                let e = s.chars().next().ok_or(BAD)?;
                *s = &s[e.len_utf8()..];
                out.push(match e {
                    '"' | '\\' | '/' => e,
                    'n' => '\n',
                    't' => '\t',
                    'r' => '\r',
                    'b' => '\x08',
                    'f' => '\x0c',
                    'u' => {
                        let hex = s.get(..4).ok_or(BAD)?;
                        if !hex.bytes().all(|b| b.is_ascii_hexdigit()) {
                            return Err(BAD.into());
                        }
                        *s = &s[4..];
                        char::from_u32(u32::from_str_radix(hex, 16).map_err(|_| BAD)?).ok_or(BAD)?
                    }
                    _ => return Err(BAD.into()),
                });
            }
            c if c < ' ' => return Err(BAD.into()),
            _ => out.push(c),
        }
    }
    Err(BAD.into())
}
#[derive(Default)]
struct Fields {
    single: BTreeMap<String, String>,
    paths: Vec<String>,
    blocks: Vec<String>,
}
impl Fields {
    fn ticket(mut self) -> Result<Ticket> {
        let mut required = |k: &str| {
            self.single
                .remove(k)
                .filter(|v| !v.trim().is_empty())
                .ok_or_else(|| format!("missing {k}"))
        };
        let t = Ticket {
            id: required("id")?,
            title: required("title")?,
            lane: Lane::parse(&required("lane")?)?,
            status: Status::parse(&required("status")?)?,
            owned_paths: self.paths,
            blocks: self.blocks,
            parent: self.single.remove("parent"),
            discovered_from: self.single.remove("discovered_from"),
            acceptance_cmd: self.single.remove("acceptance_cmd"),
            gherkin_ref: self.single.remove("gherkin_ref"),
            pr_ref: self.single.remove("pr_ref"),
        };
        if !self.single.is_empty()
            || t.owned_paths.iter().any(|p| {
                p.trim().is_empty() || Path::new(p).is_absolute() || p.split('/').any(|c| c == "..")
            })
            || t.blocks.iter().any(|b| b.trim().is_empty())
        {
            return Err("invalid ticket fields".into());
        }
        Ok(t)
    }
}
fn parse(mut s: &str) -> Result<Ticket> {
    let mut f = Fields::default();
    let mut seen = std::collections::BTreeSet::new();
    if !take(&mut s, "{") {
        return Err(BAD.into());
    }
    loop {
        let key = string(&mut s)?;
        if !seen.insert(key.clone()) || !take(&mut s, ":") {
            return Err(BAD.into());
        }
        match key.as_str() {
            "blocks" | "owned_paths" => {
                let a = if key == "blocks" {
                    &mut f.blocks
                } else {
                    &mut f.paths
                };
                if !take(&mut s, "[") {
                    return Err(BAD.into());
                }
                if !take(&mut s, "]") {
                    loop {
                        a.push(string(&mut s)?);
                        if take(&mut s, "]") {
                            break;
                        }
                        if !take(&mut s, ",") {
                            return Err(BAD.into());
                        }
                    }
                }
            }
            "parent" | "discovered_from" | "acceptance_cmd" | "gherkin_ref" | "pr_ref"
                if take(&mut s, "null") => {}
            _ => {
                f.single.insert(key, string(&mut s)?);
            }
        }
        if take(&mut s, "}") {
            break;
        }
        if !take(&mut s, ",") {
            return Err(BAD.into());
        }
    }
    if !s.trim().is_empty() {
        return Err(BAD.into());
    }
    f.ticket()
}
fn overlap(a: &Ticket, b: &Ticket) -> bool {
    a.owned_paths.iter().any(|x| {
        b.owned_paths.iter().any(|y| {
            let normalize = |path: &str| {
                Path::new(path)
                    .components()
                    .filter(|c| *c != std::path::Component::CurDir)
                    .collect::<std::path::PathBuf>()
            };
            let (x, y) = (normalize(x), normalize(y));
            x.starts_with(&y) || y.starts_with(&x)
        })
    })
}
fn blocked(t: &Ticket, all: &[Ticket]) -> bool {
    all.iter()
        .any(|b| matches!(b.status, Open | InProgress) && b.blocks.contains(&t.id))
}
#[must_use]
pub fn ready(all: &[Ticket], disjoint: bool, limit: usize) -> Vec<&Ticket> {
    let mut selected = Vec::new();
    for t in all {
        if selected.len() == limit {
            break;
        }
        if t.status == Open
            && !blocked(t, all)
            && (!disjoint
                || !all
                    .iter()
                    .filter(|b| b.status == InProgress)
                    .chain(selected.iter().copied())
                    .any(|b| overlap(t, b)))
        {
            selected.push(t)
        }
    }
    selected
}
fn validate(all: &[Ticket]) -> Result<()> {
    let mut degrees = BTreeMap::new();
    for t in all {
        if degrees.insert(&t.id, 0usize).is_some() {
            return Err("duplicate id".into());
        }
    }
    for t in all {
        for b in &t.blocks {
            if let Some(n) = degrees.get_mut(b) {
                *n += 1
            }
        }
    }
    let mut queue: Vec<_> = all.iter().filter(|t| degrees[&t.id] == 0).collect();
    let mut count = 0;
    while let Some(t) = queue.pop() {
        count += 1;
        for b in &t.blocks {
            if let Some(n) = degrees.get_mut(b) {
                *n -= 1;
                if *n == 0 {
                    queue.push(all.iter().find(|x| x.id == *b).ok_or(BAD)?);
                }
            }
        }
    }
    if count != all.len() {
        return Err("blocking cycle".into());
    }
    Ok(())
}
struct Lock(std::path::PathBuf);
impl Drop for Lock {
    fn drop(&mut self) {
        if !self.0.as_os_str().is_empty() {
            let _ = fs::remove_file(&self.0);
        }
    }
}
fn io(e: std::io::Error) -> String {
    e.to_string()
}
pub fn run(mut args: Vec<String>) -> Result<String> {
    let mut path = std::path::PathBuf::from(".agent/tickets/tickets.jsonl");
    if let Some(i) = args.iter().position(|a| a == "--store") {
        if i + 1 >= args.len() {
            return Err("missing store".into());
        }
        path = args.remove(i + 1).into();
        args.remove(i);
    }
    let mut args = args.into_iter();
    let cmd = args.next().ok_or("missing command")?;
    if !matches!(
        cmd.as_str(),
        "add" | "list" | "ready" | "claim" | "close" | "verify"
    ) {
        return Err("unknown command".into());
    }
    let mut lock = None;
    if !matches!(cmd.as_str(), "list" | "ready") {
        if let Some(dir) = path.parent() {
            fs::create_dir_all(dir).map_err(io)?;
        }
        let p = path.with_added_extension("lock");
        fs::File::create_new(&p).map_err(io)?;
        lock = Some(Lock(p));
    }
    let mut all = match fs::read_to_string(&path) {
        Ok(s) => s.lines().map(parse).collect::<Result<Vec<_>>>()?,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Vec::new(),
        Err(e) => return Err(io(e)),
    };
    validate(&all)?;

    if matches!(cmd.as_str(), "list" | "ready") {
        let (mut json, mut disjoint, mut limit, mut status) = (false, false, usize::MAX, None);
        while let Some(a) = args.next() {
            match a.as_str() {
                "--json" => json = true,
                "--disjoint" if cmd == "ready" => disjoint = true,
                "--limit" if cmd == "ready" => {
                    limit = args
                        .next()
                        .ok_or("missing limit")?
                        .parse()
                        .map_err(|_| "invalid limit")?
                }
                "--status" if cmd == "list" => {
                    status = Some(Status::parse(&args.next().ok_or("missing status")?)?)
                }
                _ => return Err("invalid option".into()),
            }
        }
        let rows = if cmd == "ready" {
            ready(&all, disjoint, limit)
        } else {
            all.iter()
                .filter(|t| status.is_none_or(|s| s == t.status))
                .collect()
        };
        return Ok(if json {
            format!(
                "[{}]\n",
                rows.iter().map(|t| t.json()).collect::<Vec<_>>().join(",")
            )
        } else {
            rows.iter()
                .map(|t| format!("{}\t{}\t{}\n", t.id, t.status.label(), t.title))
                .collect()
        });
    }
    if cmd == "add" {
        let mut f = Fields::default();
        f.single.insert("status".into(), "open".into());
        while let Some(a) = args.next() {
            let v = args.next().ok_or("missing value")?;
            match a.as_str() {
                "--owned-path" | "--owned-paths" => f.paths.push(v),
                "--blocks" => f.blocks.push(v),
                "--id" | "--title" | "--lane" | "--parent" | "--discovered-from"
                | "--acceptance-cmd" | "--gherkin-ref" | "--pr-ref" => {
                    f.single.insert(a[2..].replace('-', "_"), v);
                }
                _ if !a.starts_with('-') && !f.single.contains_key("id") => {
                    f.single.insert("id".into(), a);
                    f.single.insert("title".into(), v);
                }
                _ => return Err("invalid add option".into()),
            }
        }
        all.push(f.ticket()?);
        validate(&all)?;
    } else {
        let id = args.next().ok_or("missing argument")?;
        let i = all
            .iter()
            .position(|t| t.id == id)
            .ok_or("unknown ticket")?;
        let next = match (cmd.as_str(), all[i].status) {
            ("claim", Open)
                if !blocked(&all[i], &all)
                    && !all
                        .iter()
                        .any(|t| t.status == InProgress && overlap(t, &all[i])) =>
            {
                InProgress
            }
            ("close", InProgress) => {
                if let Some(flag) = args.next() {
                    if flag != "--pr" {
                        return Err("invalid option".into());
                    }
                    {
                        all[i].pr_ref = Some(args.next().ok_or("missing PR")?)
                    }
                }
                Closed
            }
            ("verify", Closed) => VerifiedLive,
            _ => return Err("invalid transition or conflict".into()),
        };
        if args.next().is_some() {
            return Err("unexpected argument".into());
        }
        all[i].status = next;
    }
    let tmp = path.with_added_extension("tmp");
    let mut file = fs::File::create_new(&tmp).map_err(io)?;
    let mut cleanup = Lock(tmp);
    for t in all {
        writeln!(file, "{}", t.json()).map_err(io)?;
    }
    file.sync_all().map_err(io)?;
    fs::rename(&cleanup.0, path).map_err(io)?;
    cleanup.0.clear();
    drop(lock);
    Ok(String::new())
}
#[cfg(test)]
mod tests {
    use super::*;
    fn ticket(id: &str, path: &str) -> Ticket {
        parse(&format!(r#"{{"id":"{id}","title":"test","lane":"host-hardware","status":"open","owned_paths":["{path}"]}}"#)).expect("ticket")
    }
    #[test]
    fn codec() {
        let mut t = ticket("a", "src");
        t.title = "雪\n\t\\\"".into();
        t.acceptance_cmd = Some("test".into());
        assert_eq!(parse(&t.json()).expect("decode"), t);
        assert!(parse("{}").is_err());
        assert!(parse(&t.json().replace("src", "../src")).is_err());
    }
    #[test]
    fn scheduling() {
        let mut a = ticket("a", "src");
        a.status = InProgress;
        let mut b = ticket("b", "src/lib");
        let c = ticket("c", "src2");
        let mut d = ticket("d", "src2/lib");
        b.blocks.push("d".into());
        d.blocks.push("b".into());
        assert!(validate(&[b.clone(), d.clone()]).is_err());
        d.blocks.clear();
        let all = [a, b, c, d];
        assert_eq!(ready(&all, true, 10), vec![&all[2]]);
        assert_eq!(ready(&all, false, 1), vec![&all[1]]);
        assert_eq!(ready(&all, true, 0), [] as [&Ticket; 0]);
        assert_eq!(ready(&all, false, 10).len(), 2);
    }
    #[test]
    fn cli() {
        let dir = std::env::temp_dir().join(format!("tickets-{}", std::process::id()));

        let path = dir.join("store");
        let call = |s: &str| {
            run(["--store", path.to_str().expect("path")]
                .into_iter()
                .chain(s.split_whitespace())
                .map(String::from)
                .collect())
        };
        assert!(call("--help").is_err());
        assert!(!dir.exists());
        fs::create_dir(&dir).expect("test directory");
        call("add a first --lane vm-verifiable --blocks b").expect("add");
        call("add b next --lane host-hardware").expect("add");
        assert!(call("claim b").is_err());
        assert!(call("verify a").is_err());
        call("claim a").expect("claim");
        call("close a --pr 42").expect("close");
        assert!(call("ready --json --disjoint")
            .expect("ready")
            .contains("next"));
        call("verify a").expect("verify");
        assert!(call("list --status verified_live --json")
            .expect("list")
            .contains("42"));
        call("claim b").expect("claim");
        call("add c third --lane host-hardware --owned-path ./src").expect("add");
        call("add d fourth --lane host-hardware --owned-path src").expect("add");
        call("add e fifth --lane host-hardware --owned-path src/lib.rs").expect("add");
        let rows = call("ready --json --disjoint").expect("ready");
        assert!(rows.contains("third"));
        assert!(!rows.contains("fourth") && !rows.contains("fifth"));
        call("claim c").expect("claim");
        assert!(call("claim d").is_err());
        assert!(call("claim e").is_err());
        fs::remove_file(path).expect("cleanup");
        fs::remove_dir(dir).expect("cleanup");
    }
}
