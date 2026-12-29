fn main() {
    match ouros_tickets::run(std::env::args().skip(1).collect()) {
        Ok(s) => print!("{s}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(1)
        }
    }
}
