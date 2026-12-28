use std::{env, fs, path::PathBuf, process::ExitCode};
const HELP: &str =
    "Usage: ouros-alerts [--dir PATH] [--count | --json] [--severity LEVEL] [-h | --help]";
struct Parser<'a>(&'a str);
impl<'a> Parser<'a> {
    fn take(&mut self, c: char) -> bool {
        self.0 = self.0.trim_start_matches([' ', '\n', '\r', '\t']);
        if let Some(rest) = self.0.strip_prefix(c) {
            self.0 = rest;
            true
        } else {
            false
        }
    }
    fn string(&mut self) -> Option<String> {
        if !self.take('"') {
            return None;
        }
        let mut s = String::new();
        loop {
            let c = self.0.chars().next()?;
            self.0 = &self.0[c.len_utf8()..];
            match c {
                '"' => return Some(s),
                '\\' => {
                    let e = *self.0.as_bytes().first()?;
                    if !e.is_ascii() {
                        return None;
                    }
                    self.0 = &self.0[1..];
                    s.push(match e {
                        b'u' => {
                            let mut n = self.hex()?;
                            if (0xd800..=0xdbff).contains(&n) {
                                if let Some(rest) = self.0.strip_prefix("\\u") {
                                    let mut next = Parser(rest);
                                    let low = next.hex()?;
                                    if (0xdc00..=0xdfff).contains(&low) {
                                        self.0 = next.0;
                                        n = 65536 + (n - 0xd800) * 1024 + low - 0xdc00;
                                    }
                                }
                            }
                            char::from_u32(n).unwrap_or(char::REPLACEMENT_CHARACTER)
                        }
                        b'n' => '\n',
                        b'r' => '\r',
                        b't' => '\t',
                        b'b' => '\x08',
                        b'f' => '\x0c',
                        b'/' | b'"' | b'\\' => e as char,
                        _ => return None,
                    });
                }
                c if c < ' ' => return None,
                _ => s.push(c),
            }
        }
    }
    fn hex(&mut self) -> Option<u32> {
        let h = self.0.get(..4)?;
        if !h.bytes().all(|b| b.is_ascii_hexdigit()) {
            return None;
        }
        self.0 = &self.0[4..];
        u32::from_str_radix(h, 16).ok()
    }
    fn digits(&mut self) -> bool {
        let len = self.0.len();
        self.0 = self.0.trim_start_matches(|c: char| c.is_ascii_digit());
        len != self.0.len()
    }
    fn value(&mut self, depth: usize) -> Option<()> {
        if depth > 128 {
            return None;
        }
        let object = self.take('{');
        if object || self.take('[') {
            let end = if object { '}' } else { ']' };
            if !self.take(end) {
                loop {
                    if object {
                        self.string()?;
                        self.take(':').then_some(())?;
                    }
                    self.value(depth + 1)?;
                    if self.take(end) {
                        break;
                    }
                    self.take(',').then_some(())?;
                }
            }
        } else if self.0.starts_with('"') {
            self.string()?;
        } else if let Some(rest) = ["null", "true", "false", "NaN", "Infinity", "-Infinity"]
            .iter()
            .find_map(|s| self.0.strip_prefix(s))
        {
            self.0 = rest;
        } else {
            self.0 = self.0.strip_prefix('-').unwrap_or(self.0);
            if let Some(rest) = self.0.strip_prefix('0') {
                self.0 = rest
            } else {
                self.digits().then_some(())?;
            }
            if let Some(rest) = self.0.strip_prefix('.') {
                self.0 = rest;
                self.digits().then_some(())?;
            }
            if let Some(rest) = self.0.strip_prefix(['e', 'E']) {
                self.0 = rest.strip_prefix(['+', '-']).unwrap_or(rest);
                self.digits().then_some(())?;
            }
        }
        Some(())
    }
    fn fields(&mut self) -> Option<std::collections::HashMap<String, &'a str>> {
        let mut map = std::collections::HashMap::new();
        self.take('{').then_some(())?;
        if !self.take('}') {
            loop {
                let key = self.string()?;
                self.take(':').then_some(())?;
                let start = self.0;
                self.value(0)?;
                map.insert(key, start[..start.len() - self.0.len()].trim());
                if self.take('}') {
                    break;
                }
                self.take(',').then_some(())?;
            }
        }
        Some(map)
    }
}
fn expiration(value: &str) -> Option<u64> {
    let stamp = value
        .strip_suffix('Z')
        .or_else(|| value.strip_suffix("+00:00"))?;
    let (date, time) = stamp.split_once('T')?;
    let (year, rest) = date.split_once('-')?;
    let (month, day) = rest.split_once('-')?;
    let (hour, rest) = time.split_once(':')?;
    let (minute, second) = rest.split_once(':')?;
    let number = |part: &str, width| {
        if part.len() == width && part.bytes().all(|b| b.is_ascii_digit()) {
            part.parse::<u64>().ok()
        } else {
            None
        }
    };
    let year = number(year, 4)?;
    let month = number(month, 2)?;
    let day = number(day, 2)?;
    let hour = number(hour, 2)?;
    let minute = number(minute, 2)?;
    let second = number(second, 2)?;
    let leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    let lengths = [
        31,
        28 + u64::from(leap),
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ];
    if !(1..=12).contains(&month)
        || day == 0
        || day > lengths[month as usize - 1]
        || hour >= 24
        || minute >= 60
        || second >= 60
    {
        return None;
    }
    if year < 1970 {
        return Some(0);
    }
    let leap_days = |y: u64| y / 4 - y / 100 + y / 400;
    let days = (year - 1970) * 365 + leap_days(year - 1) - leap_days(1969)
        + lengths[..month as usize - 1].iter().sum::<u64>()
        + day
        - 1;
    Some(days * 86400 + hour * 3600 + minute * 60 + second)
}

fn pending<'a>(input: &'a str, level: Option<&str>) -> Option<Vec<(String, String, &'a str)>> {
    let mut root = Parser(input);
    let fields = root.fields()?;
    if !root.0.trim_matches([' ', '\t', '\n', '\r']).is_empty() {
        return None;
    }
    let mut array = Parser(fields.get("alerts")?);
    array.take('[').then_some(())?;
    let now = std::time::SystemTime::now()
        .duration_since(std::time::SystemTime::UNIX_EPOCH)
        .ok()
        .map(|d| d.as_secs());
    let mut rows = Vec::new();
    if !array.take(']') {
        loop {
            let start = array.0;
            let fields = array.fields()?;
            let field = |key| {
                fields
                    .get(key)
                    .and_then(|v| Parser(v).string())
                    .unwrap_or_default()
            };
            let severity = field("severity");
            if field("status") == "pending"
                && expiration(&field("expires_at"))
                    .zip(now)
                    .is_none_or(|(expiry, now)| expiry > now)
                && level.is_none_or(|l| l == severity)
            {
                let line = ["id", "severity", "autonomy_boundary", "source", "title"]
                    .map(field)
                    .join("  ");
                rows.push((
                    field("created_at"),
                    line,
                    start[..start.len() - array.0.len()].trim(),
                ));
            }
            if array.take(']') {
                break;
            }
            array.take(',').then_some(())?;
        }
    }
    rows.sort_by(|a, b| a.0.cmp(&b.0));
    Some(rows)
}
fn run(mut args: impl Iterator<Item = String>) -> Result<(String, bool), String> {
    let mut dir = None;
    let mut level = None;
    let mut count = false;
    let mut json = false;
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => return Ok((HELP.into(), false)),
            "--dir" => dir = Some(PathBuf::from(args.next().ok_or(HELP)?)),
            "--severity" => level = Some(args.next().ok_or(HELP)?),
            "--count" => count = true,
            "--json" => json = true,
            _ => return Err(HELP.into()),
        }
    }
    let dir = dir
        .or_else(|| env::var_os("ATTENTION_QUEUE_DIR").map(PathBuf::from))
        .unwrap_or_else(|| {
            PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../.agents/attention")
        });
    let path = dir.join("ATTENTION.json");
    let input = match fs::read_to_string(&path) {
        Ok(input) => Some(input),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => None,
        Err(error) => return Err(format!("Cannot read {}: {error}", path.display())),
    };
    let rows = if let Some(input) = &input {
        pending(input, level.as_deref())
            .ok_or_else(|| format!("Invalid alert queue JSON in {}", path.display()))?
    } else {
        Vec::new()
    };
    let output = if count {
        rows.len().to_string()
    } else if json {
        format!(
            "[{}]",
            rows.iter().map(|r| r.2).collect::<Vec<_>>().join(",")
        )
    } else if rows.is_empty() {
        "No pending alerts.".into()
    } else {
        rows.iter()
            .map(|r| r.1.as_str())
            .collect::<Vec<_>>()
            .join("\n")
    };
    Ok((output, !rows.is_empty()))
}
fn main() -> ExitCode {
    match run(env::args().skip(1)) {
        Ok((output, active)) => {
            println!("{output}");
            ExitCode::from(u8::from(active))
        }
        Err(error) => {
            eprintln!("{error}");
            ExitCode::from(2)
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    fn cli(input: &str, args: &[&str]) -> String {
        invoke(input, args).unwrap().0
    }
    fn invoke(input: &str, args: &[&str]) -> Result<(String, bool), String> {
        let dir = env::temp_dir().join(format!(
            "ouros-alerts-{}-{}",
            std::process::id(),
            std::thread::current().name().unwrap()
        ));
        fs::create_dir_all(&dir).unwrap();
        fs::write(dir.join("ATTENTION.json"), input).unwrap();
        run(["--dir", dir.to_str().unwrap()]
            .into_iter()
            .chain(args.iter().copied())
            .map(String::from))
    }
    const DATA: &str = r#"{"alerts":[{"status":"approved"},{"status":"pending","severity":"high","title":"a\"b"}]}"#;
    #[test]
    fn expired_pending() {
        let input = r#"{"alerts":[{"status":"pending","expires_at":"2000-01-01T00:00:00Z"}]}"#;
        assert_eq!(cli(input, &["--count"]), "0");
        assert_eq!(cli(input, &["--json"]), "[]");
        assert_eq!(expiration("1970-01-02T00:00:00+00:00"), Some(86400));
    }
    #[test]
    fn count() {
        assert_eq!(cli(DATA, &["--count"]), "1")
    }
    #[test]
    fn json() {
        assert_eq!(
            cli(DATA, &["--json"]),
            r#"[{"status":"pending","severity":"high","title":"a\"b"}]"#
        )
    }
    #[test]
    fn severity() {
        assert_eq!(cli(DATA, &["--severity", "low", "--count"]), "0")
    }
    #[test]
    fn malformed() {
        for input in ["", r#"{"alerts":[{"status":"pending"},]}"#] {
            assert!(invoke(input, &["--json"])
                .unwrap_err()
                .contains("Invalid alert queue JSON"));
        }
    }
    #[test]
    fn python_payload() {
        let input = r#"{"alerts":[{"status":"pending","title":"\udcff","values":[NaN,Infinity,-Infinity]}]}"#;
        assert_eq!(cli(input, &["--count"]), "1");
        assert_eq!(Parser(r#""\udcff""#).string().unwrap(), "�");
    }
    #[test]
    fn missing() {
        let dir = env::temp_dir().join(format!("ouros-alerts-missing-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        assert_eq!(
            run(["--dir", dir.to_str().unwrap(), "--count"]
                .into_iter()
                .map(String::from))
            .unwrap(),
            ("0".into(), false)
        )
    }
    #[test]
    fn help() {
        assert_eq!(run(["--help".into()].into_iter()).unwrap().0, HELP)
    }
}
