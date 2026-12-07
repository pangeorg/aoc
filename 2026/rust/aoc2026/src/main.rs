use std::env;
use std::fs;
use std::process;
use std::time::Instant;
pub mod solutions;
pub mod utils;

fn main() {
    let args: Vec<String> = env::args().collect();

    if args.len() != 4 {
        eprintln!("Usage: ec <day> <part> <input-file>");
        eprintln!("Example: ec 15 3 input.txt");
        process::exit(1);
    }

    let day = &args[1];
    let part = &args[2];
    let input_file = &args[3];

    let start = Instant::now();

    let contents = fs::read_to_string(input_file).unwrap_or_else(|err| {
        eprintln!("Error reading file '{}': {}", input_file, err);
        process::exit(1);
    });

    let result = match (day.as_str(), part.as_str()) {
        ("1", "1") => solutions::day01::part1(&contents),
        ("1", "2") => solutions::day01::part2(&contents),
        ("2", "1") => solutions::day02::part1(&contents),
        _ => {
            eprintln!("Unknown day {} part {}", day, part);
            process::exit(1);
        }
    };

    let elapsed = start.elapsed();

    println!("Result: {}", result);
    println!("Took: {:.8?}", elapsed);
}
