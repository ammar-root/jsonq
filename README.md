# jsonq

Validate, pretty-print and query JSON from a file or stdin using dotted paths.

Python 3.8+, standard library only. No install step.

## Usage

```
python3 jsonq.py data.json --check
python3 jsonq.py data.json -q "users[0].name"
curl -s https://example.com/api | python3 jsonq.py -q "items[-1]" --compact
```

Exit codes: 0 ok, 1 invalid JSON (with line and column), 2 path not found. Strings print raw; other values print as sorted, indented JSON.

## Tests

```
python3 -m unittest
```

## License

MIT
