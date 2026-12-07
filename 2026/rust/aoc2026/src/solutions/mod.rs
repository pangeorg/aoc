use std::fmt::Display;

pub mod day01;
pub mod day02;

#[derive(PartialEq, Eq, Debug)]
pub enum SolutionKind {
    Number(u64),
    Text(String),
}

impl Display for SolutionKind {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            SolutionKind::Number(number) => u64::fmt(number, f),
            SolutionKind::Text(text) => String::fmt(text, f),
        }
    }
}
