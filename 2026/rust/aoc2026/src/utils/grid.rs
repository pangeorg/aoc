use std::fmt;

pub type Row = usize;
pub type Col = usize;
pub type Position = (Row, Col);
pub type Direction = (i64, i64);

pub fn step(pos: &Position, dir: &Direction, distance: i64) -> Position {
    let x = ((pos.0 as i64 + dir.0) * distance) as usize;
    let y = ((pos.1 as i64 + dir.1) * distance) as usize;
    (x, y)
}

#[derive(Debug)]
pub struct Grid<T> {
    pub width: usize,
    pub height: usize,
    pub items: Vec<Vec<T>>,
}

impl<T: fmt::Display> fmt::Display for Grid<T> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        for row in &self.items {
            for item in row {
                write!(f, "{}", item)?;
            }
            writeln!(f)?;
        }
        Ok(())
    }
}

impl<T> Grid<T> {
    pub fn new(items: Vec<Vec<T>>) -> Self {
        Grid {
            width: items[0].len(),
            height: items.len(),
            items,
        }
    }

    pub fn row(&self, idx: usize) -> impl Iterator<Item = &T> {
        self.items[idx].iter()
    }

    pub fn col(&self, idx: usize) -> impl Iterator<Item = &T> + '_ {
        (0..self.height).map(move |row| &self.items[row][idx])
    }

    pub fn rows(&self) -> impl Iterator<Item = impl Iterator<Item = &T>> {
        self.items.iter().map(|row| row.iter())
    }

    pub fn cols(&self) -> impl Iterator<Item = impl Iterator<Item = &T> + '_> + '_ {
        (0..self.width).map(move |col| self.col(col))
    }

    pub fn at(&self, position: &Position) -> &T {
        &self.items[position.0][position.1]
    }

    pub fn set(&mut self, position: &Position, value: T) {
        self.items[position.0][position.1] = value;
    }

    pub fn iter(&self) -> impl Iterator<Item = &T> {
        self.items.iter().flat_map(|row| row.iter())
    }

    pub fn in_bounds(&self, pos: &Position) -> bool {
        pos.0 < self.height && pos.1 < self.width
    }

    pub fn find_all<F>(&self, predicate: F) -> Vec<Position>
    where
        F: Fn(&T) -> bool,
    {
        self.items
            .iter()
            .enumerate()
            .flat_map(|(row, items)| {
                items
                    .iter()
                    .enumerate()
                    .filter(|(_, item)| predicate(item))
                    .map(move |(col, _)| (row, col))
            })
            .collect()
    }
}
