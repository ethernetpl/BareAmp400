"""Minimalny parser netlisty KiCada (format kicad-cli sch export netlist)."""
import re


def _tokens(text):
    for m in re.finditer(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text):
        tok = m.group(0)
        if tok[0] == '"':
            yield ("s", tok[1:-1].replace('\\"', '"'))
        else:
            yield ("t", tok)


def parse_sexpr(text):
    stack = [[]]
    for kind, tok in _tokens(text):
        if kind == "t" and tok == "(":
            stack.append([])
        elif kind == "t" and tok == ")":
            lst = stack.pop()
            stack[-1].append(lst)
        else:
            stack[-1].append(tok)
    return stack[0][0]


def _find(node, key):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == key]


def _val(node, key, default=None):
    f = _find(node, key)
    return f[0][1] if f and len(f[0]) > 1 else default


def read_netlist(path):
    """Zwraca (components, nets): components[ref] = {value, footprint},
    nets[name] = [(ref, pin), ...]."""
    root = parse_sexpr(open(path, encoding="utf-8").read())
    comps = {}
    for c in _find(_find(root, "components")[0], "comp"):
        props = {_val(p, "name"): _val(p, "value", "") for p in _find(c, "property")}
        comps[_val(c, "ref")] = {"value": _val(c, "value"), "footprint": _val(c, "footprint"),
                                 "uuid": _val(c, "tstamps"), "datasheet": _val(c, "datasheet", ""),
                                 "description": _val(c, "description", ""), "props": props}
    nets = {}
    for n in _find(_find(root, "nets")[0], "net"):
        nets[_val(n, "name")] = [(_val(x, "ref"), _val(x, "pin")) for x in _find(n, "node")]
    return comps, nets


if __name__ == "__main__":
    import sys
    comps, nets = read_netlist(sys.argv[1])
    print(len(comps), "elementow,", len(nets), "sieci")
    for name, nodes in nets.items():
        print(f"{name}: " + " ".join(f"{r}.{p}" for r, p in nodes))
