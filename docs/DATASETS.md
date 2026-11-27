# Dataset Documentation

## Overview

The application uses four JSON datasets totaling
441,839 bytes.

## Dataset Inventory

| Dataset | Bytes |
|---------|------:|
| starbucks.json | 206732 |
| dunkin.json | 100614 |
| boston_Coffee.json | 94828 |
| triology.json | 39665 |

## Schema Differences

### Starbucks

Contains sections, nested subcategories, menu items,
currency information, and locations.

### Dunkin'

Contains menu sections, individual items,
restaurant information, and correction records.

### Boston Coffeehouse

Contains menu categories, flavors, restaurant information,
price information, and correction records.

### Trilogy Coffeehouse

Contains categories, items, featured item identifiers,
business information, and data notes.

## Data Integration Challenge

The datasets do not share a single standardized schema.
Recursive traversal allows the backend to retrieve records
from different nesting levels and data structures.

## Data Quality Considerations

- Missing prices
- Different menu category structures
- Inconsistent naming conventions
- Nested product records
- Potentially outdated menu information
- Differences in available business information

## Example Retrieval Case

Query: iced mocha

Confirmed matching records include:

- Starbucks: Iced Caffe Mocha
- Starbucks: Iced White Chocolate Mocha
- Starbucks: Iced Peppermint Mocha
- Dunkin': Cocoa Mocha Iced Signature Latte

The ranked retrieval system is designed to prioritize
records matching both requested characteristics.
