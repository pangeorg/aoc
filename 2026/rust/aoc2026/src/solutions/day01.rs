use std::{collections::HashMap, hash::Hash};

use crate::solutions::SolutionKind;

#[derive(Debug, Clone)]
struct Counter<T>
where
    T: Hash + Eq,
{
    map: HashMap<T, u64>,
}

impl<T> Counter<T>
where
    T: Hash + Eq,
{
    pub fn top_n(&self, n: usize) -> Vec<(&T, u64)> {
        let mut v: Vec<_> = self.map.values().zip(self.map.keys()).collect();
        v.sort_by_key(|x| x.0);
        let x: Vec<_> = v.iter().rev().take(n).map(|x| (x.1, *x.0)).collect();
        x
    }

    pub fn least_n(&self, n: usize) -> Vec<(&T, u64)> {
        let mut v: Vec<_> = self.map.values().zip(self.map.keys()).collect();
        v.sort_by_key(|x| x.0);
        let x: Vec<_> = v.iter().take(n).map(|x| (x.1, *x.0)).collect();
        x
    }
}

impl<T> From<Vec<T>> for Counter<T>
where
    T: Hash + Eq + Copy,
{
    fn from(value: Vec<T>) -> Self {
        let mut map: HashMap<T, u64> = HashMap::new();
        for v in value.iter() {
            match map.get(v) {
                Some(cnt) => {
                    map.insert(*v, cnt + 1);
                }
                _ => {
                    map.insert(*v, 1 as u64);
                }
            }
        }
        Counter { map }
    }
}

fn parse(text: &str) -> Vec<u64> {
    text.trim().lines().map(|x| x.parse().unwrap()).collect()
}

pub fn part1(text: &str) -> SolutionKind {
    let values = parse(text);
    let counter = Counter::from(values);
    let top_3 = counter.top_n(3).iter().fold(1, |acc, c| acc * c.0);
    SolutionKind::Number(top_3 as u64)
}

pub fn part2(text: &str) -> SolutionKind {
    let values = parse(text);
    let counter = Counter::from(values);
    let least_3 = counter.least_n(3).iter().fold(1, |acc, c| acc * c.0);
    SolutionKind::Number(least_3 as u64)
}
