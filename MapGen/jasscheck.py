"""A small JASS syntax / type checker (pjass-like) used to validate generated map scripts offline.

Usage: python jasscheck.py script.j      (checks against common.j + Blizzard.j from the game MPQs)
"""
import os
import re
import sys

KEYWORDS = {'function', 'endfunction', 'takes', 'returns', 'nothing', 'local', 'set', 'call', 'if', 'then', 'elseif', 'else',
            'endif', 'loop', 'endloop', 'exitwhen', 'return', 'globals', 'endglobals', 'constant', 'native', 'type',
            'extends', 'array', 'and', 'or', 'not', 'true', 'false', 'null', 'debug'}
TOKEN_RE = re.compile(r'''
    \s*(?:
      (?P<str>"(?:[^"\\\n]|\\.)*")
     |(?P<raw>'(?:[^'\\\n]|\\.){1,4}')
     |(?P<real>\d+\.\d*|\.\d+)
     |(?P<hex>0[xX][0-9a-fA-F]+|\$[0-9a-fA-F]+)
     |(?P<int>\d+)
     |(?P<id>[A-Za-z_][A-Za-z0-9_]*)
     |(?P<op>==|!=|<=|>=|[-+*/<>=(),\[\]])
    )''', re.X)

BASIC = {'integer', 'real', 'boolean', 'string', 'code', 'handle', 'nothing'}


class Err(Exception):
    pass


def strip_comment(line):
    out = []
    in_str = False
    i = 0
    while i < len(line):
        c = line[i]
        if in_str:
            out.append(c)
            if c == '\\':
                i += 1
                if i < len(line):
                    out.append(line[i])
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
                out.append(c)
            elif c == '/' and line[i:i + 2] == '//':
                break
            else:
                out.append(c)
        i += 1
    return ''.join(out)


def tokenize(line):
    toks = []
    pos = 0
    line = line.rstrip()
    while pos < len(line):
        m = TOKEN_RE.match(line, pos)
        if not m or m.end() == pos:
            if line[pos:].strip() == '':
                break
            raise Err('bad token near %r' % line[pos:pos + 20])
        pos = m.end()
        kind = m.lastgroup
        toks.append((kind, m.group(kind)))
    return toks


class Env:
    def __init__(self):
        self.types = {t: None for t in BASIC}
        self.types['handle'] = None
        self.funcs = {}        # name -> (param types, return type)
        self.globals = {}      # name -> (type, is_array, is_const)

    def is_sub(self, a, b):
        """can a value of type a be used where b is expected"""
        if a == b:
            return True
        if a == 'nothing' or b == 'nothing':
            return False
        if a == 'integer' and b == 'real':
            return True
        if a == 'null':
            return b not in ('integer', 'real', 'boolean')
        t = a
        seen = 0
        while t in self.types and self.types[t] is not None and seen < 20:
            t = self.types[t]
            if t == b:
                return True
            seen += 1
        return False

    def comparable(self, a, b):
        return self.is_sub(a, b) or self.is_sub(b, a) or {a, b} <= {'integer', 'real'}


class Parser:
    def __init__(self, env, name):
        self.env = env
        self.name = name
        self.errors = []
        self.defined_funcs = set()

    def error(self, ln, msg):
        self.errors.append('%s:%d: %s' % (self.name, ln, msg))

    # ---------------------------------------------------------- expressions
    def expr(self, toks, pos, scope, ln):
        return self.p_or(toks, pos, scope, ln)

    def p_or(self, toks, pos, scope, ln):
        t, pos = self.p_and(toks, pos, scope, ln)
        while pos < len(toks) and toks[pos] == ('id', 'or'):
            t2, pos = self.p_and(toks, pos + 1, scope, ln)
            if t != 'boolean' or t2 != 'boolean':
                self.error(ln, "'or' needs booleans (%s, %s)" % (t, t2))
            t = 'boolean'
        return t, pos

    def p_and(self, toks, pos, scope, ln):
        t, pos = self.p_not(toks, pos, scope, ln)
        while pos < len(toks) and toks[pos] == ('id', 'and'):
            t2, pos = self.p_not(toks, pos + 1, scope, ln)
            if t != 'boolean' or t2 != 'boolean':
                self.error(ln, "'and' needs booleans (%s, %s)" % (t, t2))
            t = 'boolean'
        return t, pos

    def p_not(self, toks, pos, scope, ln):
        if pos < len(toks) and toks[pos] == ('id', 'not'):
            t, pos = self.p_not(toks, pos + 1, scope, ln)
            if t != 'boolean':
                self.error(ln, "'not' needs boolean (%s)" % t)
            return 'boolean', pos
        return self.p_cmp(toks, pos, scope, ln)

    def p_cmp(self, toks, pos, scope, ln):
        t, pos = self.p_add(toks, pos, scope, ln)
        if pos < len(toks) and toks[pos][0] == 'op' and toks[pos][1] in ('==', '!=', '<', '>', '<=', '>='):
            op = toks[pos][1]
            t2, pos = self.p_add(toks, pos + 1, scope, ln)
            if op in ('==', '!='):
                if not self.env.comparable(t, t2):
                    self.error(ln, 'cannot compare %s %s %s' % (t, op, t2))
            else:
                if not ({t, t2} <= {'integer', 'real'}):
                    self.error(ln, 'cannot order-compare %s %s %s' % (t, op, t2))
            return 'boolean', pos
        return t, pos

    def p_add(self, toks, pos, scope, ln):
        t, pos = self.p_mul(toks, pos, scope, ln)
        while pos < len(toks) and toks[pos][0] == 'op' and toks[pos][1] in ('+', '-'):
            op = toks[pos][1]
            t2, pos = self.p_mul(toks, pos + 1, scope, ln)
            if t == 'string' or t2 == 'string':
                if op != '+' or not (t in ('string', 'null') and t2 in ('string', 'null')):
                    self.error(ln, 'bad string operation %s %s %s' % (t, op, t2))
                t = 'string'
            elif t in ('integer', 'real') and t2 in ('integer', 'real'):
                t = 'real' if 'real' in (t, t2) else 'integer'
            else:
                self.error(ln, 'bad arithmetic %s %s %s' % (t, op, t2))
                t = 'integer'
        return t, pos

    def p_mul(self, toks, pos, scope, ln):
        t, pos = self.p_unary(toks, pos, scope, ln)
        while pos < len(toks) and toks[pos][0] == 'op' and toks[pos][1] in ('*', '/'):
            t2, pos = self.p_unary(toks, pos + 1, scope, ln)
            if t in ('integer', 'real') and t2 in ('integer', 'real'):
                t = 'real' if 'real' in (t, t2) else 'integer'
            else:
                self.error(ln, 'bad arithmetic %s * %s' % (t, t2))
                t = 'integer'
        return t, pos

    def p_unary(self, toks, pos, scope, ln):
        if pos < len(toks) and toks[pos][0] == 'op' and toks[pos][1] in ('-', '+'):
            t, pos = self.p_unary(toks, pos + 1, scope, ln)
            if t not in ('integer', 'real'):
                self.error(ln, 'unary minus on %s' % t)
            return t, pos
        return self.p_primary(toks, pos, scope, ln)

    def p_primary(self, toks, pos, scope, ln):
        if pos >= len(toks):
            self.error(ln, 'unexpected end of expression')
            return 'integer', pos
        kind, val = toks[pos]
        if kind == 'int' or kind == 'hex':
            return 'integer', pos + 1
        if kind == 'raw':
            return 'integer', pos + 1
        if kind == 'real':
            return 'real', pos + 1
        if kind == 'str':
            return 'string', pos + 1
        if kind == 'op' and val == '(':
            t, pos = self.expr(toks, pos + 1, scope, ln)
            if pos >= len(toks) or toks[pos] != ('op', ')'):
                self.error(ln, "expected ')'")
            else:
                pos += 1
            return t, pos
        if kind == 'id':
            if val == 'true' or val == 'false':
                return 'boolean', pos + 1
            if val == 'null':
                return 'null', pos + 1
            if val == 'function':
                if pos + 1 < len(toks) and toks[pos + 1][0] == 'id':
                    fn = toks[pos + 1][1]
                    if fn not in self.env.funcs:
                        self.error(ln, 'function %s is not defined (yet)' % fn)
                    return 'code', pos + 2
                self.error(ln, "bad 'function' expression")
                return 'code', pos + 1
            if val in KEYWORDS:
                self.error(ln, 'unexpected keyword %s in expression' % val)
                return 'integer', pos + 1
            # function call?
            if pos + 1 < len(toks) and toks[pos + 1] == ('op', '('):
                return self.call(toks, pos, scope, ln)
            # array access?
            if pos + 1 < len(toks) and toks[pos + 1] == ('op', '['):
                vt = self.lookup(val, scope, ln)
                idx, p2 = self.expr(toks, pos + 2, scope, ln)
                if idx != 'integer':
                    self.error(ln, 'array index must be integer (got %s)' % idx)
                if p2 >= len(toks) or toks[p2] != ('op', ']'):
                    self.error(ln, "expected ']'")
                    return vt[0], p2
                return vt[0], p2 + 1
            vt = self.lookup(val, scope, ln)
            return vt[0], pos + 1
        self.error(ln, 'unexpected token %r' % (val,))
        return 'integer', pos + 1

    def lookup(self, name, scope, ln):
        if name in scope:
            return scope[name]
        if name in self.env.globals:
            g = self.env.globals[name]
            return g
        self.error(ln, 'undeclared variable %s' % name)
        return ('integer', False, False)

    def call(self, toks, pos, scope, ln):
        name = toks[pos][1]
        pos += 2
        args = []
        if pos < len(toks) and toks[pos] == ('op', ')'):
            pos += 1
        else:
            while True:
                t, pos = self.expr(toks, pos, scope, ln)
                args.append(t)
                if pos < len(toks) and toks[pos] == ('op', ','):
                    pos += 1
                    continue
                if pos < len(toks) and toks[pos] == ('op', ')'):
                    pos += 1
                    break
                self.error(ln, "expected ',' or ')' in call to %s" % name)
                break
        if name not in self.env.funcs:
            self.error(ln, 'call to undefined function %s' % name)
            return 'nothing', pos
        ptypes, rtype = self.env.funcs[name]
        if len(ptypes) != len(args):
            self.error(ln, '%s expects %d args, got %d' % (name, len(ptypes), len(args)))
        else:
            for i, (pt, at) in enumerate(zip(ptypes, args)):
                if not self.env.is_sub(at, pt):
                    self.error(ln, 'arg %d of %s: %s given, %s expected' % (i + 1, name, at, pt))
        return rtype, pos

    # ---------------------------------------------------------- declarations
    def parse_type_name(self, tok, ln):
        if tok[0] != 'id':
            self.error(ln, 'type expected')
            return 'integer'
        if tok[1] not in self.env.types:
            self.error(ln, 'unknown type %s' % tok[1])
        return tok[1]

    def parse_file(self, text, is_lib=False, defer_bodies=False):
        lines = text.replace('\r', '').split('\n')
        state = 'top'
        cur = None
        scope = None
        blocks = []     # stack of 'if' / 'loop'
        rtype = None
        for ln, raw in enumerate(lines, 1):
            line = strip_comment(raw).strip()
            if not line:
                continue
            try:
                toks = tokenize(line)
            except Err as e:
                self.error(ln, str(e))
                continue
            if not toks:
                continue
            first = toks[0][1] if toks[0][0] == 'id' else None
            if state == 'top':
                if first == 'type':
                    # type X extends Y
                    if len(toks) >= 4 and toks[2][1] == 'extends':
                        self.env.types[toks[1][1]] = toks[3][1]
                    else:
                        self.error(ln, 'bad type declaration')
                    continue
                if first == 'globals':
                    state = 'globals'
                    continue
                if first == 'constant' and len(toks) > 1 and toks[1][1] == 'native' or first == 'native':
                    i = 2 if first == 'constant' else 1
                    self.parse_native(toks, i, ln)
                    continue
                if first == 'function' or (first == 'constant' and len(toks) > 1 and toks[1][1] == 'function'):
                    i = 2 if first == 'constant' else 1
                    cur, scope, rtype = self.parse_func_header(toks, i, ln)
                    state = 'func'
                    blocks = []
                    continue
                self.error(ln, 'unexpected top-level statement: %s' % line[:40])
                continue
            if state == 'globals':
                if first == 'endglobals':
                    state = 'top'
                    continue
                self.parse_global(toks, ln)
                continue
            if state == 'func':
                if first == 'endfunction':
                    if blocks:
                        self.error(ln, 'unclosed block %s' % blocks[-1])
                    state = 'top'
                    cur = None
                    continue
                self.parse_stmt(toks, ln, scope, blocks, rtype)
                continue
        if state != 'top':
            self.error(len(lines), 'file ended inside %s' % state)

    def parse_native(self, toks, i, ln):
        # name takes ... returns T
        name = toks[i][1]
        ptypes, rtype = self.parse_takes_returns(toks, i + 1, ln, None)
        self.env.funcs[name] = (ptypes, rtype)

    def parse_takes_returns(self, toks, i, ln, scope):
        ptypes = []
        if toks[i][1] != 'takes':
            self.error(ln, "expected 'takes'")
            return ptypes, 'nothing'
        i += 1
        if toks[i][1] == 'nothing':
            i += 1
        else:
            while True:
                tn = self.parse_type_name(toks[i], ln)
                pn = toks[i + 1][1]
                ptypes.append(tn)
                if scope is not None:
                    self.name_taken(pn, ln)
                    scope[pn] = (tn, False, False)
                i += 2
                if i < len(toks) and toks[i] == ('op', ','):
                    i += 1
                    continue
                break
        if i >= len(toks) or toks[i][1] != 'returns':
            self.error(ln, "expected 'returns'")
            return ptypes, 'nothing'
        rt = toks[i + 1][1]
        if rt != 'nothing' and rt not in self.env.types:
            self.error(ln, 'unknown return type %s' % rt)
        return ptypes, rt

    def name_taken(self, name, ln):
        """a variable cannot be called like a type or a function (pjass: "race already defined as type"; the game
        refuses the whole script)"""
        if name in self.env.types:
            self.error(ln, 'variable %s has the name of a type' % name)
        elif name in self.env.funcs:
            self.error(ln, 'variable %s has the name of a function' % name)

    def parse_func_header(self, toks, i, ln):
        name = toks[i][1]
        scope = {}
        ptypes, rtype = self.parse_takes_returns(toks, i + 1, ln, scope)
        if name in self.defined_funcs:
            self.error(ln, 'function %s defined twice' % name)
        if name in self.env.globals:
            # pjass: "already defined as variable"; the game refuses the script and drops back to the menu with no message
            self.error(ln, 'function %s has the same name as a global' % name)
        self.defined_funcs.add(name)
        self.env.funcs[name] = (ptypes, rtype)
        return name, scope, rtype

    def parse_global(self, toks, ln):
        i = 0
        const = False
        if toks[0][1] == 'constant':
            const = True
            i = 1
        tn = self.parse_type_name(toks[i], ln)
        i += 1
        arr = False
        if i < len(toks) and toks[i][1] == 'array':
            arr = True
            i += 1
        name = toks[i][1]
        i += 1
        if name in self.env.globals and not name.startswith('gg_'):
            self.error(ln, 'global %s declared twice' % name)
        elif name in self.env.funcs:
            self.error(ln, 'global %s has the same name as a function' % name)
        elif name in self.env.types:
            self.error(ln, 'global %s has the name of a type' % name)
        self.env.globals[name] = (tn, arr, const)
        if i < len(toks) and toks[i] == ('op', '='):
            t, p = self.expr(toks, i + 1, {}, ln)
            if not self.env.is_sub(t, tn):
                self.error(ln, 'global %s: %s assigned to %s' % (name, t, tn))

    def parse_stmt(self, toks, ln, scope, blocks, rtype):
        first = toks[0][1]
        if first == 'local':
            tn = self.parse_type_name(toks[1], ln)
            i = 2
            arr = False
            if toks[i][1] == 'array':
                arr = True
                i += 1
            name = toks[i][1]
            i += 1
            if name in scope:
                self.error(ln, 'local %s redeclared' % name)
            self.name_taken(name, ln)
            scope[name] = (tn, arr, False)
            if i < len(toks) and toks[i] == ('op', '='):
                t, p = self.expr(toks, i + 1, scope, ln)
                if not self.env.is_sub(t, tn):
                    self.error(ln, 'local %s: %s assigned to %s' % (name, t, tn))
            return
        if first == 'set':
            name = toks[1][1]
            vt = self.lookup(name, scope, ln)
            i = 2
            if i < len(toks) and toks[i] == ('op', '['):
                idx, i = self.expr(toks, i + 1, scope, ln)
                if idx != 'integer':
                    self.error(ln, 'array index must be integer')
                if toks[i] != ('op', ']'):
                    self.error(ln, "expected ']'")
                i += 1
                if not vt[1]:
                    self.error(ln, '%s is not an array' % name)
            elif vt[1]:
                self.error(ln, 'array %s used without index' % name)
            if vt[2]:
                self.error(ln, 'assignment to constant %s' % name)
            if i >= len(toks) or toks[i] != ('op', '='):
                self.error(ln, "expected '='")
                return
            t, p = self.expr(toks, i + 1, scope, ln)
            if p != len(toks):
                self.error(ln, 'trailing tokens after expression')
            if not self.env.is_sub(t, vt[0]):
                self.error(ln, 'set %s: %s assigned to %s' % (name, t, vt[0]))
            return
        if first == 'call':
            if len(toks) < 3 or toks[2] != ('op', '('):
                self.error(ln, 'bad call statement')
                return
            t, p = self.call(toks, 1, scope, ln)
            if p != len(toks):
                self.error(ln, 'trailing tokens after call')
            return
        if first == 'if':
            t, p = self.expr(toks, 1, scope, ln)
            if t != 'boolean':
                self.error(ln, 'if condition is %s' % t)
            if p >= len(toks) or toks[p][1] != 'then':
                self.error(ln, "expected 'then'")
            blocks.append('if')
            return
        if first == 'elseif':
            if not blocks or blocks[-1] != 'if':
                self.error(ln, 'elseif without if')
            t, p = self.expr(toks, 1, scope, ln)
            if t != 'boolean':
                self.error(ln, 'elseif condition is %s' % t)
            if p >= len(toks) or toks[p][1] != 'then':
                self.error(ln, "expected 'then'")
            return
        if first == 'else':
            if not blocks or blocks[-1] != 'if':
                self.error(ln, 'else without if')
            return
        if first == 'endif':
            if not blocks or blocks[-1] != 'if':
                self.error(ln, 'endif without if')
            else:
                blocks.pop()
            return
        if first == 'loop':
            blocks.append('loop')
            return
        if first == 'endloop':
            if not blocks or blocks[-1] != 'loop':
                self.error(ln, 'endloop without loop')
            else:
                blocks.pop()
            return
        if first == 'exitwhen':
            t, p = self.expr(toks, 1, scope, ln)
            if t != 'boolean':
                self.error(ln, 'exitwhen condition is %s' % t)
            if 'loop' not in blocks:
                self.error(ln, 'exitwhen outside loop')
            return
        if first == 'return':
            if len(toks) == 1:
                if rtype != 'nothing':
                    self.error(ln, 'return without value in function returning %s' % rtype)
            else:
                t, p = self.expr(toks, 1, scope, ln)
                if rtype == 'nothing':
                    self.error(ln, 'return with value in function returning nothing')
                elif not self.env.is_sub(t, rtype):
                    self.error(ln, 'return %s from function returning %s' % (t, rtype))
            return
        if first == 'debug':
            return
        self.error(ln, 'unknown statement: %s' % ' '.join(t[1] for t in toks[:4]))


def load_env():
    sys.path.insert(0, '.')
    import gamedata as g
    env = Env()
    ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_aiw_src', 'ref_131')
    for name in ('Scripts/common.j', 'Scripts/Blizzard.j'):
        p = Parser(env, name)
        f131 = os.path.join(ref, name.split('/')[1])      # 1.31 (the version the user plays), else the game's 1.24 files
        text = open(f131, encoding='latin1').read() if os.path.isfile(f131) else g.read(name).decode('latin1')
        p.parse_file(text, is_lib=True)
        if p.errors:
            print('\n'.join(p.errors[:15]))
            print('... %d errors while loading %s' % (len(p.errors), name))
    return env


def check(text, name='war3map.j', env=None):
    env = env or load_env()
    p = Parser(env, name)
    p.parse_file(text)
    return p.errors


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest':
        load_env()
        print('library files parsed')
        sys.exit(0)
    text = open(sys.argv[1], encoding='latin1').read()
    errs = check(text, sys.argv[1])
    for e in errs:
        print(e)
    print('%d error(s)' % len(errs))
    sys.exit(1 if errs else 0)
