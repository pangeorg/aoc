use std::collections::HashMap;

use crate::solutions::SolutionKind;

fn distance(left: usize, right: usize, len: usize) -> usize {
    if left == right {
        return len;
    }
    if right < left {
        return len - left + right;
    }
    right - left
}

fn build_distances(input: &str) -> HashMap<(char, char), usize> {
    let mut result: HashMap<(char, char), usize> = HashMap::new();

    let chars: Vec<char> = input.chars().collect();
    for i in 0..input.len() {
        let start = chars.get(i).unwrap();
        for k in i..i + input.len() + 1 {
            let index = k % input.len();
            let end = chars.get(index).unwrap();
            result.insert((*start, *end), distance(i, index, input.len()));
        }
    }
    result
}

fn program_cost(text: &str, distances: &HashMap<(char, char), usize>) -> usize {
    let mut current = 'r';

    let mut total = 0b0;
    for v in text.trim().chars() {
        total += distances.get(&(current, v)).unwrap();
        current = v;
    }
    total
}

pub fn part1(text: &str) -> SolutionKind {
    let distances = build_distances("roygbv");
    let total = program_cost(text, &distances);
    SolutionKind::Number(total as u64)
}

pub fn part2(text: &str) -> SolutionKind {
    let distances = build_distances("roygbv");
    let cost = HashMap::from([
        ("Mercury", 0.4),
        ("Venus", 0.7),
        ("Earth", 1.0),
        ("Mars", 1.5),
    ]);
    let total = program_cost(text, &distances);
    SolutionKind::Number(total as u64)
}
