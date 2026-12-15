#!/usr/bin/env python
"""기능 ↔ 소스 ↔ 테스트 매핑 도구. 설계는 specs/MAPPING.md에 있다.

    .venv\\Scripts\\python.exe tools\\trace.py check            매핑 · ID 검증 (위반이 있으면 종료 코드 1)
    .venv\\Scripts\\python.exe tools\\trace.py build            specs/traceability.md 다시 만들기
    .venv\\Scripts\\python.exe tools\\trace.py impact           git diff → 영향받는 기능 · 테스트
    .venv\\Scripts\\python.exe tools\\trace.py run              검증 → 영향 범위 테스트 실행 (--all 이면 전체 회귀)
    .venv\\Scripts\\python.exe tools\\trace.py query --feature F-BLOG-001 | --file 경로[::심볼] | --test T-...

표준 라이브러리만 쓴다(Python 3.10 이상). 쓰는 파일은 specs/traceability.md 하나뿐이다.
"""
import argparse
import ast
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from collections import OrderedDict, defaultdict
from pathlib import Path

CHECKLIST = "specs/FEATURE_CHECKLIST.md"
MAP = "specs/trace-map.json"
OUT = "specs/traceability.md"
APP = "bakerydemo/"
TEMPLATES = "bakerydemo/templates/"
STATIC = "bakerydemo/static/"
TESTS = "tests/"
MODULE = "(module)"

FID = re.compile(r"^F-([A-Z]+)-(\d{3})$")
TID = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")
FEATURE_ROW = re.compile(r"^\| (F-[^ |]+) \| (.+?) \| (필수|인접|밖) \| (확인|일부|코드만) \|\s*(.*?)\s*\|$")
DOMAIN_ROW = re.compile(r"^\| `([A-Z]+)` \| .+? \| .+? \| \d+ \|$")
TPL_REF = re.compile(r"{%\s*(?:extends|include)\s+[\"']([^\"']+)[\"']")
TPL_LOAD = re.compile(r"{%\s*load\s+([^%]+?)\s*%}")
TPL_STATIC = re.compile(r"{%\s*static\s+[\"']([^\"']+)[\"']")
TAG_RENAMED = re.compile(r"register\.\w+\(\s*[\"']|register\.\w+\([^)]*\bname\s*=")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def git(root, *args, check=True):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=str(root),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit("git %s 실패: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout if r.returncode == 0 else None


def pat_re(pattern):
    """경로 패턴 → 정규식. ** 는 폴더를 넘고, * 는 한 단계 안에서만 맞는다."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile("^" + out + "$")


def snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def node_file(node):
    return node.split("::", 1)[0]


class Trace:
    def __init__(self, root):
        self.root = Path(root)
        self.problems = []  # (수준, 코드, 내용) — 수준: "위반"(실패) | "누락"(보고)
        listed = git(self.root, "ls-files", "-co", "--exclude-standard").splitlines()
        self.files = sorted(f for f in listed if (self.root / f).is_file())
        self.fileset = set(self.files)
        self.map = self._load_map()
        self.rules = [(pat_re(r["match"]), r) for r in self.map.get("rules", [])]
        self.features, self.domains = self._load_features()
        self.broken = set()            # 구문 오류로 읽지 못한 py 경로
        self.units = {}                # py 경로 → {심볼: (첫 줄, 끝 줄)}
        self.deps = defaultdict(set)   # 노드 → 그 노드가 기대는 노드
        self._build_graph()
        self.direct = {}               # 기능 → 직접 노드
        self.closure = {}              # 기능 → 직접 + 간접 노드
        self._resolve_features()
        self.tests = self._load_tests()

    # ---------- 입력 읽기 ----------
    def problem(self, level, code, msg):
        self.problems.append((level, code, msg))

    def read(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def _load_map(self):
        try:
            return json.loads(self.read(MAP), object_pairs_hook=OrderedDict)
        except (OSError, ValueError) as e:
            raise SystemExit("%s 을 읽을 수 없다: %s" % (MAP, e))

    def _load_features(self):
        feats, domains = OrderedDict(), []
        for line in self.read(CHECKLIST).splitlines():
            m = DOMAIN_ROW.match(line)
            if m:
                domains.append(m.group(1))
            m = FEATURE_ROW.match(line)
            if not m:
                continue
            fid, name, scope, level, flags = m.groups()
            if not FID.match(fid):
                self.problem("위반", "ID-형식", "기능 ID 형식이 틀렸다: %s" % fid)
            if fid in feats:
                self.problem("위반", "ID-중복", "기능 ID가 두 번 나온다: %s" % fid)
            feats[fid] = {"name": name, "scope": scope, "level": level, "retired": "retired" in flags}
        if not feats:
            raise SystemExit("%s 에서 기능 표를 찾지 못했다" % CHECKLIST)
        return feats, domains

    def rule_for(self, name):
        for rx, rule in self.rules:
            if rx.match(name):
                return rule
        return None

    # ---------- 의존 그래프 ----------
    def _py_sources(self):
        return [f for f in self.files if f.startswith(APP) and f.endswith(".py") and "/migrations/" not in f]

    @staticmethod
    def parse_units(src):
        tree = ast.parse(src)
        units = OrderedDict()
        for n in tree.body:
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                units[n.name] = (min([n.lineno] + [d.lineno for d in n.decorator_list]), n.end_lineno)
        return tree, units

    def _mod_file(self, dotted):
        p = dotted.replace(".", "/")
        for c in (p + ".py", p + "/__init__.py"):
            if c in self.fileset:
                return c
        return None

    def _sym_node(self, path, name):
        return "%s::%s" % (path, name if name in self.units.get(path, {}) else MODULE)

    def _build_graph(self):
        trees = {}
        for path in self._py_sources():
            try:
                trees[path], self.units[path] = self.parse_units(self.read(path))
            except SyntaxError as e:
                self.problem("위반", "구문-오류", "%s 를 읽을 수 없다(줄 %s) — 이 파일의 변경은 전체 실행으로 본다" % (path, e.lineno))
                trees[path], self.units[path] = None, OrderedDict()
                self.broken.add(path)
        for path, tree in trees.items():
            mod = "%s::%s" % (path, MODULE)
            self.deps[path].add(mod)
            self.deps[mod]
            for name in self.units[path]:
                self.deps[path].add("%s::%s" % (path, name))
                self.deps["%s::%s" % (path, name)].add(mod)
            if tree is None:
                continue
            imports, star = self._imports(path, tree)
            self.deps[mod].update(star)
            unit_nodes = {n.name: n for n in tree.body if getattr(n, "name", None) in self.units[path]}
            rest = [n for n in tree.body if getattr(n, "name", None) not in self.units[path]
                    and not isinstance(n, (ast.Import, ast.ImportFrom))]
            for label, body in [(MODULE, rest)] + [(k, [v]) for k, v in unit_nodes.items()]:
                self._unit_edges(path, "%s::%s" % (path, label), label, body, imports)
        for path in self.files:
            if path.startswith(TEMPLATES) and path.endswith(".html"):
                self._template_edges(path)

    def _imports(self, path, tree):
        table, star = {}, set()
        pkg = path.split("/")[:-1]
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    target = self._mod_file(a.name)
                    if target:
                        table[a.asname or a.name.split(".")[0]] = target
            elif isinstance(n, ast.ImportFrom):
                base = pkg[:len(pkg) - (n.level - 1)] if n.level else []
                dotted = ".".join(base + ([n.module] if n.module else []))
                if not dotted.startswith("bakerydemo"):
                    continue
                target = self._mod_file(dotted)
                for a in n.names:
                    sub = self._mod_file(dotted + "." + a.name)
                    if a.name == "*" and target:
                        star.add(target)
                    elif sub:
                        table[a.asname or a.name] = sub
                    elif target:
                        table[a.asname or a.name] = self._sym_node(target, a.name)
        return table, star

    def _unit_edges(self, path, node, label, body, imports):
        names, strings = set(), set()
        for stmt in body:
            for n in ast.walk(stmt):
                if isinstance(n, ast.Name):
                    names.add(n.id)
                elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                    strings.add(n.value)
        for name in names:
            if name in imports:
                self.deps[node].add(imports[name])
            if name in self.units[path] and name != label:
                self.deps[node].add("%s::%s" % (path, name))
        parts = path.split("/")
        for s in strings:
            if s.endswith(".html") and TEMPLATES + s in self.fileset:
                self.deps[node].add(TEMPLATES + s)
            elif s in self.units[path] and s != label:
                self.deps[node].add("%s::%s" % (path, s))
            else:
                m = re.match(r"^(\w+)\.(\w+)$", s)
                target = m and APP + m.group(1) + "/models.py"
                if m and m.group(2) in self.units.get(target, {}):
                    self.deps[node].add("%s::%s" % (target, m.group(2)))
        if label != MODULE and parts[-1] == "models.py" and len(parts) == 3:
            # Wagtail 관례: <앱>/models.py 의 페이지 클래스 → templates/<앱>/<snake>.html
            for suffix in (".html", "_landing.html"):
                tpl = "%s%s/%s%s" % (TEMPLATES, parts[1], snake(label), suffix)
                if tpl in self.fileset:
                    self.deps[node].add(tpl)

    def _template_edges(self, path):
        src = self.read(path)
        self.deps[path]
        for ref in TPL_REF.findall(src):
            if TEMPLATES + ref in self.fileset:
                self.deps[path].add(TEMPLATES + ref)
        for ref in TPL_STATIC.findall(src):
            if STATIC + ref in self.fileset:
                self.deps[path].add(STATIC + ref)
        used = set(re.findall(r"{%\s*(\w+)", src)) | set(re.findall(r"\|\s*(\w+)", src))
        for group in TPL_LOAD.findall(src):
            for lib in group.split(" from ")[-1].split():
                for f in self.files:
                    if not (f.startswith(APP) and f.endswith("/templatetags/%s.py" % lib)):
                        continue
                    if TAG_RENAMED.search(self.read(f)):
                        self.deps[path].add(f)  # 다른 이름으로 등록한 태그가 있으면 이름으로 좁힐 수 없다
                        continue
                    self.deps[path].add("%s::%s" % (f, MODULE))
                    self.deps[path].update("%s::%s" % (f, u) for u in self.units.get(f, {}) if u in used)

    def reach(self, nodes):
        """nodes 가 직 · 간접으로 기대는 모든 노드. '전체 실행' 규칙 파일(설정 · URL 구성)은 넘어가지 않는다."""
        seen, stack = set(), list(nodes)
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            rule = self.rule_for(node_file(n))
            if not (rule and rule["effect"] == "all"):
                stack.extend(self.deps.get(n, ()))
        return seen

    def expand(self, entry):
        """매핑 항목(경로 · 패턴 · 경로::심볼) → 노드 집합. 맞는 것이 없으면 빈 집합."""
        if "::" in entry:
            path, sym = entry.split("::", 1)
            return {entry} if sym in self.units.get(path, {}) or (sym == MODULE and path in self.units) else set()
        rx, nodes = pat_re(entry), set()
        for f in self.files:
            if rx.match(f):
                nodes.add(f)
                nodes.update(self.deps[f] if f in self.units else ())
        return nodes

    def _resolve_features(self):
        mapped = self.map.get("features", {})
        for fid in mapped:
            if fid not in self.features:
                self.problem("위반", "끊어진-참조", "매핑에 있는 %s 가 체크리스트에 없다" % fid)
        for fid, feat in self.features.items():
            entry = mapped.get(fid)
            if entry is None:
                self.problem("위반", "매핑-누락", "%s (%s) 가 %s 에 없다" % (fid, feat["name"], MAP))
                entry = {}
            nodes = set()
            for item in entry.get("direct", []):
                got = self.expand(item)
                if not got and node_file(item) in self.broken:
                    got = {node_file(item), "%s::%s" % (node_file(item), MODULE)}
                if not got:
                    self.problem("위반", "끊어진-참조", "%s 의 소스 '%s' 가 없다(파일 · 심볼이 지워졌거나 이름이 바뀌었다)" % (fid, item))
                nodes |= got
            if not nodes and not entry.get("external") and not feat["retired"]:
                self.problem("위반", "소스-없음", "%s 에 직접 소스도 external 표시도 없다" % fid)
            self.direct[fid] = nodes
            self.closure[fid] = self.reach(nodes)

    # ---------- 테스트 읽기(정적) ----------
    def _load_tests(self):
        tests, seen = [], {}
        vocab = self.map.get("vocab", {})
        for path in self.files:
            if not (path.startswith(TESTS) and re.match(r"test_.*\.py$", path.rsplit("/", 1)[-1])):
                continue
            try:
                tree = ast.parse(self.read(path))
            except SyntaxError as e:
                self.problem("위반", "구문-오류", "%s 를 읽을 수 없다(줄 %s)" % (path, e.lineno))
                continue
            lists = {t.id: n.value for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.List)
                     for t in n.targets if isinstance(t, ast.Name)}
            for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]:
                feats, rows = [], None
                for d in fn.decorator_list:
                    if not isinstance(d, ast.Call):
                        continue
                    called = ast.unparse(d.func)
                    if called.endswith("mark.feature"):
                        feats += [a.value for a in d.args if isinstance(a, ast.Constant)]
                    elif called == "cases" and d.args:
                        arg = d.args[0]
                        rows = lists.get(arg.id) if isinstance(arg, ast.Name) else arg
                where = "%s::%s" % (path, fn.name)
                if not feats:
                    self.problem("위반", "기능-없는-테스트", "%s 에 기능 표시(@pytest.mark.feature)가 없다" % where)
                for f in feats:
                    if f not in self.features:
                        self.problem("위반", "끊어진-참조", "%s 가 가리키는 %s 가 체크리스트에 없다" % (where, f))
                    elif self.features[f]["retired"]:
                        self.problem("위반", "끊어진-참조", "%s 가 retired 기능 %s 를 가리킨다" % (where, f))
                if not isinstance(rows, ast.List):
                    self.problem("위반", "ID-없는-테스트", "%s 에 사례 목록(@cases)이 없거나 읽을 수 없다" % where)
                    continue
                for row in rows.elts:
                    kw = {k.arg: k.value for k in getattr(row, "keywords", [])}
                    first = (row.args[0] if getattr(row, "args", None) else kw.get("tid"))
                    tid = first.value if isinstance(first, ast.Constant) else None
                    m = TID.match(tid or "")
                    if not m:
                        self.problem("위반", "ID-형식", "%s 의 사례 ID가 없거나 형식이 틀렸다: %r" % (where, tid))
                        continue
                    kind = kw["kind"].value if isinstance(kw.get("kind"), ast.Constant) else None
                    also = [e.value for e in kw["also"].elts if isinstance(e, ast.Constant)] if isinstance(kw.get("also"), ast.List) else []
                    retired = isinstance(kw.get("retired"), ast.Constant) and kw["retired"].value is True
                    if tid in seen:
                        self.problem("위반", "ID-중복", "%s 가 두 번 나온다: %s, %s" % (tid, seen[tid], where))
                    seen[tid] = where
                    if "F-%s-%s" % (m.group(1), m.group(2)) not in feats:
                        self.problem("위반", "ID-불일치", "%s 의 앞부분이 %s 의 기능 표시(%s)와 다르다" % (tid, where, ", ".join(feats) or "없음"))
                    if m.group(3) not in vocab.get("types", []):
                        self.problem("위반", "용어-위반", "%s 의 TYPE '%s' 는 승인된 값이 아니다" % (tid, m.group(3)))
                    if kind not in vocab.get("kinds", []):
                        self.problem("위반", "용어-위반", "%s 의 kind %r 는 승인된 값이 아니다" % (tid, kind))
                    for f in also:
                        if f not in self.features:
                            self.problem("위반", "끊어진-참조", "%s 의 also 가 가리키는 %s 가 체크리스트에 없다" % (tid, f))
                    tests.append({"tid": tid, "file": path, "func": fn.name, "kind": kind, "retired": retired,
                                  "features": sorted({"F-%s-%s" % (m.group(1), m.group(2))} | set(also)),
                                  "node": "%s::%s[%s]" % (path, fn.name, tid)})
        return tests

    def tests_for(self, fid):
        return [t for t in self.tests if fid in t["features"] and not t["retired"]]

    # ---------- 테스트 구축 기준(specs/TEST_STANDARDS.md 8.1절)의 정적 검사 ----------
    def lint_tests(self):
        """H-05 ~ H-11 가운데 테스트 코드를 읽어서 잡을 수 있는 것."""
        allowed = set(sys.stdlib_module_names) | {"pytest", "tests"}
        writes = {"save", "delete", "create", "get_or_create", "bulk_create", "add_child", "save_revision", "publish"}
        banned_imports = {"random", "socket", "requests", "urllib.request", "http.client"}
        banned_calls = {"time.sleep", "pytest.skip", "pytest.xfail", "datetime.now", "datetime.datetime.now",
                        "date.today", "datetime.date.today", "time.time"}
        bodies, fixtures, factories = {}, {}, {}

        def is_fixture(deco):
            return ast.unparse(deco.func if isinstance(deco, ast.Call) else deco).endswith("pytest.fixture")

        for path in self.files:
            name = path.rsplit("/", 1)[-1]
            if not path.startswith(TESTS) or not name.endswith(".py"):
                continue
            try:
                tree = ast.parse(self.read(path))
            except SyntaxError:
                continue  # 구문 오류는 _load_tests 가 보고한다
            is_test, is_conftest = bool(re.match(r"test_.*\.py$", name)), name == "conftest.py"
            if TESTS + "support/factories/" in path:
                for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == "Meta"]:
                    for a in [n for n in cls.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)]:
                        if any(isinstance(t, ast.Name) and t.id == "model" for t in a.targets):
                            factories.setdefault(a.value.value, []).append("%s:%d" % (path, cls.lineno))
            if not (is_test or is_conftest):
                continue
            for node in ast.walk(tree):
                where = "%s:%d" % (path, getattr(node, "lineno", 0))
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                    for mod in mods:
                        if is_test and mod.split(".")[0] not in allowed:
                            self.problem("위반", "표준-위반", "H-05 %s 가 %s 를 직접 import 한다 — tests.support 를 거친다" % (where, mod))
                        if mod in banned_imports:
                            self.problem("위반", "표준-위반", "H-11 %s 가 %s 를 쓴다(난수 · 네트워크 금지)" % (where, mod))
                elif isinstance(node, ast.FunctionDef):
                    for deco in node.decorator_list:
                        text = ast.unparse(deco)
                        if is_fixture(deco):
                            if is_test:
                                self.problem("위반", "표준-위반", "H-06 %s 의 Fixture %s 는 conftest.py 에 둔다" % (where, node.name))
                            else:
                                fixtures.setdefault(node.name, []).append(where)
                            if re.search(r"scope\s*=\s*[\"'](module|class)[\"']", text):
                                self.problem("위반", "표준-위반", "H-11 %s 의 Fixture %s 가 module · class 범위다" % (where, node.name))
                        if re.search(r"mark\.(skip|skipif|xfail)\b", text):
                            self.problem("위반", "표준-위반", "H-11 %s 가 %s 로 테스트를 건너뛰거나 실패를 허용한다" % (where, text.split("(")[0]))
                        if is_test and "mark.parametrize" in text:
                            self.problem("위반", "표준-위반", "H-10 %s 가 cases() 를 거치지 않고 parametrize 를 쓴다" % where)
                    if is_test and node.name.startswith("test") and node in tree.body:
                        bodies.setdefault(ast.dump(ast.Module(body=node.body, type_ignores=[])), []).append("%s::%s" % (path, node.name))
                elif isinstance(node, ast.Call):
                    called = ast.unparse(node.func)
                    if called in banned_calls:
                        self.problem("위반", "표준-위반", "H-11 %s 가 %s 를 부른다" % (where, called))
                    if is_test and isinstance(node.func, ast.Attribute) and node.func.attr in writes:
                        self.problem("위반", "표준-위반", "H-07 %s 가 모델을 직접 만들거나 고친다(.%s) — Factory · states 를 거친다" % (where, node.func.attr))
                    if is_test and called == "Case":
                        why = {k.arg: k.value for k in node.keywords}.get("why")
                        if why is None or (isinstance(why, ast.Constant) and not why.value):
                            self.problem("위반", "표준-위반", "H-10 %s 의 사례에 why(선정 근거)가 없다" % where)
        for model, places in sorted(factories.items()):
            if len(places) > 1:
                self.problem("위반", "표준-위반", "H-08 모델 %s 를 만드는 Factory 가 둘 이상이다: %s" % (model, ", ".join(places)))
        for name, places in sorted(fixtures.items()):
            if len(places) > 1:
                self.problem("위반", "표준-위반", "H-08 Fixture %s 가 두 곳에 있다: %s" % (name, ", ".join(places)))
        for places in bodies.values():
            if len(places) > 1:
                self.problem("위반", "표준-위반", "H-09 본문이 같은 테스트 함수: %s — 하나로 합치고 사례 행으로 나눈다" % ", ".join(places))

    # ---------- 검증 ----------
    def validate(self):
        self.lint_tests()
        for fid in self.features:
            m = FID.match(fid)
            if m and m.group(1) not in self.domains:
                self.problem("위반", "용어-위반", "%s 의 DOMAIN 이 체크리스트 2절 표에 없다" % fid)
        covered = set().union(*self.closure.values()) if self.closure else set()
        for path in self.files:
            if not path.startswith(APP) or "/migrations/" in path:
                continue
            rule = self.rule_for(path)
            if rule:
                continue
            nodes = ([path] if path not in self.units else
                     ["%s::%s" % (path, u) for u in self.units[path]] or ["%s::%s" % (path, MODULE)])
            if not any(n in covered for n in nodes):
                self.problem("위반", "매핑-안-된-소스", "%s 가 어떤 기능에도 걸려 있지 않다 — %s 에 더한다" % (path, MAP))
                continue
            for n in nodes:
                if n not in covered and not self.rule_for(n):
                    self.problem("누락", "매핑-안-된-심볼", "%s 가 어떤 기능에도 걸려 있지 않다" % n)
        for path in self.files:
            if not path.startswith(APP) and not self.rule_for(path):
                self.problem("누락", "규칙-없는-파일", "%s 에 맞는 규칙이 없다 — 바뀌면 전체 실행이 된다" % path)
        required = self.map.get("policy", {}).get("require_tests_for", [])
        for scope in ("필수", "인접", "밖"):
            gaps = [f for f, feat in self.features.items()
                    if feat["scope"] == scope and not feat["retired"] and not self.tests_for(f)]
            if gaps:
                self.problem("위반" if scope in required else "누락", "테스트-없는-기능",
                             "%s %d개: %s" % (scope, len(gaps), self.ids(gaps)))
        old = git(self.root, "show", "HEAD:" + OUT, check=False)
        if old:
            ids = set(re.findall(r"\b[FT]-[A-Z]+-\d{3}(?:-[A-Z]+-\d{3})?\b", old))
            now = set(self.features) | {t["tid"] for t in self.tests}
            for gone in sorted(ids - now):
                self.problem("위반", "ID-사라짐", "%s 가 사라졌다 — 지우지 말고 retired 로 남긴다" % gone)
        try:
            current = self.read(OUT)
        except OSError:
            current = None
        if current is None or current.replace("\r\n", "\n") != self.render():
            self.problem("위반", "낡은-매핑-문서", "%s 가 지금 매핑과 다르다 — `trace.py build` 를 돌린다" % OUT)
        return self.problems

    # ---------- 매핑 문서 ----------
    def file_features(self):
        """파일 → (직접 기능, 간접 기능)."""
        direct, indirect = defaultdict(set), defaultdict(set)
        for fid in self.features:
            dfiles = {node_file(n) for n in self.direct[fid]}
            for f in dfiles:
                direct[f].add(fid)
            for f in {node_file(n) for n in self.closure[fid]} - dfiles:
                indirect[f].add(fid)
        return direct, indirect

    @staticmethod
    def ids(fids):
        """F-NAV-001, F-NAV-002, F-BLOG-001 → NAV 001 · 002 / BLOG 001"""
        groups = OrderedDict()
        for f in sorted(fids):
            groups.setdefault(f.split("-")[1], []).append(f.split("-")[2])
        return " / ".join("%s %s" % (d, " · ".join(n)) for d, n in groups.items()) or "—"

    def render(self):
        mapped = self.map.get("features", {})
        direct, indirect = self.file_features()
        live = [t for t in self.tests if not t["retired"]]
        L = ["# traceability — 기능 ↔ 소스 ↔ 테스트 매핑", "",
             "도구가 만든 파일이다. **손으로 고치지 않는다** — `tools/trace.py build` 가 다시 쓴다.",
             "원본은 `%s`(기능), `%s`(기능 → 소스), `tests/` 의 테스트 코드(테스트 → 기능)이고, 구조는 `specs/MAPPING.md` 에 있다." % (CHECKLIST, MAP),
             "간접 소스는 코드에서 계산한 것이다(import · 템플릿 extends/include/load/static · 템플릿 이름 문자열).", "",
             "## 1. 요약", "", "| 항목 | 수 |", "|---|---|",
             "| 기능 | %d |" % len(self.features),
             "| 테스트 사례 | %d |" % len(live),
             "| 테스트가 있는 기능 | %d |" % sum(1 for f in self.features if self.tests_for(f)),
             "| 프로젝트 소스가 있는 기능 | %d |" % sum(1 for f in self.features if self.direct[f]),
             "| 프레임워크가 제공하는 기능(프로젝트 소스 없음) | %d |" % sum(1 for f in self.features if not self.direct[f]),
             "| 기능에 걸린 소스 파일 | %d |" % len(set(direct) | set(indirect)), "",
             "## 2. 기능 → 소스 → 테스트", "",
             "소스 경로는 `bakerydemo/` 를 뺀 것이다. `파일::이름` 은 그 파일의 클래스 · 함수 하나를 뜻한다.", "",
             "| 기능 | 이름 | 범위 | 직접 소스 | 간접 | 테스트 |", "|---|---|---|---|---|---|"]
        for fid, feat in self.features.items():
            entry = mapped.get(fid, {})
            src = ", ".join("`%s`" % (s[len(APP):] if s.startswith(APP) else s) for s in entry.get("direct", []))
            if entry.get("external"):
                src = (src + " + " if src else "") + "(%s 제공)" % entry["external"]
            n_ind = len({node_file(n) for n in self.closure[fid]} - {node_file(n) for n in self.direct[fid]})
            L.append("| %s%s | %s | %s | %s | %d | %d |" % (fid, " (retired)" if feat["retired"] else "", feat["name"],
                                                           feat["scope"], src or "—", n_ind, len(self.tests_for(fid))))
        L += ["", "## 3. 소스 → 기능", "",
              "이 파일이 바뀌면 영향받는 기능이다. 직접 = 매핑에 적힌 것, 간접 = 그 소스를 거쳐 닿는 것.", "",
              "| 소스 | 직접 | 간접 |", "|---|---|---|"]
        for f in sorted(set(direct) | set(indirect)):
            L.append("| `%s` | %s | %s |" % (f, self.ids(direct[f]), self.ids(indirect[f] - direct[f])))
        L += ["", "## 4. 테스트 → 기능", ""]
        if self.tests:
            L += ["| 테스트 | 기능 | 축 | 자리 | 상태 |", "|---|---|---|---|---|"]
            for t in sorted(self.tests, key=lambda t: t["tid"]):
                L.append("| %s | %s | %s | `%s::%s` | %s |" % (t["tid"], ", ".join(t["features"]), t["kind"] or "—",
                                                              t["file"], t["func"], "retired" if t["retired"] else "active"))
        else:
            L.append("테스트가 아직 없다.")
        L += ["", "## 5. 파일 규칙", "",
              "기능에 매핑하지 않고 규칙으로 다루는 경로다. 위에서부터 먼저 맞는 규칙이 쓰인다.", "",
              "| 경로 | 바뀌면 | 이유 |", "|---|---|---|"]
        effect = {"all": "전체 실행", "none": "테스트 없음", "uncovered": "테스트 없음(검증 수단 없음)", "self": "그 파일의 테스트만"}
        for _, r in self.rules:
            L.append("| `%s` | %s | %s |" % (r["match"], effect.get(r["effect"], r["effect"]), r["why"]))
        gaps = [f for f, feat in self.features.items() if not feat["retired"] and not self.tests_for(f)]
        L += ["", "## 6. 누락", "", "| 항목 | 수 | 내용 |", "|---|---|---|",
              "| 테스트 없는 기능 | %d | %s |" % (len(gaps), self.ids(gaps))]
        loose = sorted(m for lv, code, m in self.problems if code in ("매핑-안-된-소스", "매핑-안-된-심볼"))
        L.append("| 기능에 걸리지 않은 소스 | %d | %s |" % (len(loose), "; ".join(m.split(" 가 ")[0] for m in loose) or "—"))
        return "\n".join(L) + "\n"

    # ---------- 영향 범위 ----------
    def changed_units(self, path, base):
        """바뀐 줄 → 바뀐 심볼. 좁힐 수 없으면 None(파일 전체)."""
        old_src = git(self.root, "show", "%s:%s" % (base, path), check=False)
        diff = git(self.root, "diff", "-U0", "--no-renames", base, "--", path, check=False)
        if old_src is None or diff is None or path not in self.units:
            return None
        try:
            _, old_units = self.parse_units(old_src)
            new_lines = self.read(path).splitlines()
        except (SyntaxError, OSError):
            return None
        new_units, old_lines, touched = self.units[path], old_src.splitlines(), set()

        def owner(units, lines, no):
            for name, (a, b) in units.items():
                if a <= no <= b:
                    return name
            text = lines[no - 1].strip() if 0 < no <= len(lines) else ""
            return "" if no > 2 and (not text or text.startswith("#")) else MODULE

        for line in diff.splitlines():
            m = HUNK.match(line)
            if not m:
                continue
            a, an, b, bn = int(m.group(1)), int(m.group(2) or 1), int(m.group(3)), int(m.group(4) or 1)
            touched |= {owner(old_units, old_lines, n) for n in range(a, a + an)}
            touched |= {owner(new_units, new_lines, n) for n in range(b, b + bn)}
        touched.discard("")
        if set(old_units) != set(new_units):
            touched.add(MODULE)  # 심볼이 생기거나 없어졌다 → 파일의 모든 심볼이 걸린다
        return {t for t in touched if t == MODULE or t in new_units}

    def changes(self, base, files=None):
        if files is not None:
            return [(f, "M" if f in self.fileset else "D", None) for f in files]
        out = []
        for line in git(self.root, "diff", "--name-status", "--no-renames", base).splitlines():
            status, path = line.split("\t", 1)
            units = self.changed_units(path, base) if status == "M" and path.endswith(".py") else None
            out.append((path, status[0], units))
        tracked = set(git(self.root, "ls-files").splitlines())
        out += [(f, "A", None) for f in self.files if f not in tracked]
        return out

    def impact(self, base="HEAD", files=None):
        rows, hit_direct, hit_indirect, full, selected_files = [], set(), set(), [], set()
        for path, status, units in self.changes(base, files):
            row = {"path": path, "status": status, "units": sorted(units) if units is not None else None}
            rule = self.rule_for(path)
            if rule and rule["effect"] in ("none", "uncovered"):
                row.update(kind=rule["effect"], why=rule["why"])
            elif rule and rule["effect"] == "self":
                row.update(kind="self", why=rule["why"])
                selected_files.add(path)
            elif rule:
                row.update(kind="all", why=rule["why"])
                full.append("%s — %s" % (path, rule["why"]))
            elif status == "D":
                row.update(kind="all", why="지워진 파일은 영향 범위를 확정할 수 없다")
                full.append("%s — 지워졌다" % path)
            elif path in self.broken:
                row.update(kind="all", why="구문 오류로 읽을 수 없다")
                full.append("%s — 구문 오류" % path)
            elif units is not None and not units:
                row.update(kind="none", why="주석 · 빈 줄만 바뀌었다")
            else:
                if path in self.units:
                    names = list(self.units[path]) + [MODULE] if units is None else units
                    nodes = {"%s::%s" % (path, n) for n in names} | ({path} if units is None else set())
                else:
                    nodes = {path}
                d = {f for f in self.features if nodes & self.direct[f]}
                i = {f for f in self.features if nodes & self.closure[f]} - d
                loose = [n for n in sorted(nodes) if "::" in n or path not in self.units
                         if not any(n in self.closure[f] for f in self.features) and not self.rule_for(n)]
                if not d and not i and not loose:
                    row.update(kind="none", why="쓰이지 않는 코드로 등록돼 있다")
                elif loose:
                    row.update(kind="all", why="매핑에 없는 소스가 있다(%s 에 더해야 한다): %s" % (MAP, ", ".join(loose)))
                    full.append("%s — 매핑에 없는 부분이 있다" % path)
                else:
                    row.update(kind="mapped", direct=sorted(d), indirect=sorted(i))
                    hit_direct |= d
                    hit_indirect |= i
            rows.append(row)
        feats = hit_direct | hit_indirect
        live = [t for t in self.tests if not t["retired"]]
        if full:
            mode, tests = "all", live
        else:
            tests = [t for t in live if set(t["features"]) & feats or t["file"] in selected_files]
            mode = "selected" if (feats or selected_files) else "none"
        return {"base": base, "mode": mode, "reasons": full, "changes": rows,
                "features_direct": sorted(hit_direct), "features_indirect": sorted(hit_indirect - hit_direct),
                "features_without_tests": sorted(f for f in feats if not self.tests_for(f)),
                "tests": [t["node"] for t in tests], "tests_total": len(live)}


# ---------- 명령 ----------
def show_problems(problems):
    for level in ("위반", "누락"):
        rows = [(c, m) for lv, c, m in problems if lv == level]
        if not rows:
            continue
        print("\n[%s] %d건" % (level, len(rows)))
        by = OrderedDict()
        for c, m in rows:
            by.setdefault(c, []).append(m)
        for c, ms in by.items():
            print("  %s (%d)" % (c, len(ms)))
            for m in ms[:40]:
                print("    - " + m)
            if len(ms) > 40:
                print("    … 외 %d건" % (len(ms) - 40))


def cmd_check(t, args):
    problems = t.validate()
    bad = sum(1 for lv, _, _ in problems if lv == "위반")
    print("기능 %d · 테스트 사례 %d · 규칙 %d" % (len(t.features), len([x for x in t.tests if not x["retired"]]), len(t.rules)))
    show_problems(problems)
    print("\n결과: %s (위반 %d, 누락 보고 %d)" % ("실패" if bad else "통과", bad, len(problems) - bad))
    return 1 if bad else 0


def cmd_build(t, args):
    t.validate()
    (t.root / OUT).write_text(t.render(), encoding="utf-8", newline="\n")
    print("%s 를 다시 썼다 (기능 %d, 테스트 사례 %d)" % (OUT, len(t.features), len(t.tests)))
    return 0


def show_impact(r):
    label = {"all": "전체", "none": "무관", "uncovered": "검증수단없음", "self": "테스트파일", "mapped": "매핑"}
    print("기준: %s · 바뀐 파일 %d개" % (r["base"], len(r["changes"])))
    for c in r["changes"]:
        where = c["path"] + ("::{%s}" % ", ".join(c["units"]) if c["units"] else "")
        if c["kind"] == "mapped":
            print("  [매핑] %s\n         직접 %s | 간접 %s" % (where, Trace.ids(c["direct"]), Trace.ids(c["indirect"])))
        else:
            print("  [%s] %s — %s" % (label[c["kind"]], where, c["why"]))
    if r["mode"] == "all":
        print("결정: 전체 실행 (테스트 %d개) — 영향 범위를 확정할 수 없는 변경이 있다" % r["tests_total"])
        for reason in r["reasons"]:
            print("  · " + reason)
    elif r["mode"] == "selected":
        n = len(r["features_direct"]) + len(r["features_indirect"])
        print("결정: 선별 실행 — 기능 %d개(직접 %d · 간접 %d), 테스트 %d / %d개"
              % (n, len(r["features_direct"]), len(r["features_indirect"]), len(r["tests"]), r["tests_total"]))
    else:
        print("결정: 실행할 테스트 없음 — 기능에 걸린 변경이 없다")
    if r["features_without_tests"]:
        print("경고: 영향받지만 테스트가 없는 기능 %d개 — %s" % (len(r["features_without_tests"]), Trace.ids(r["features_without_tests"])))
    if any(c["kind"] == "uncovered" for c in r["changes"]):
        print("경고: 이 저장소의 테스트로 검증할 수 없는 파일이 바뀌었다(위의 [검증수단없음])")


def cmd_impact(t, args):
    r = t.impact(args.base, args.files)
    print(json.dumps(r, ensure_ascii=False, indent=2)) if args.json else show_impact(r)
    return 0


def cmd_run(t, args):
    problems = t.validate()
    if any(lv == "위반" for lv, _, _ in problems):
        show_problems(problems)
        print("\n검증 위반이 있어 테스트를 돌리지 않았다.")
        return 1
    if args.all:
        live = [x for x in t.tests if not x["retired"]]
        r = {"mode": "all", "tests": [x["node"] for x in live], "tests_total": len(live)}
        print("결정: 전체 회귀 (테스트 %d개)" % len(live))
    else:
        r = t.impact(args.base)
        show_impact(r)
    if r["mode"] == "none" or not r["tests"]:
        print("실행한 테스트: 0개" + (" — 테스트가 아직 없다" if not r["tests_total"] else ""))
        return 0
    if importlib.util.find_spec("pytest") is None:
        print("pytest 가 이 Python 에 없다 — 테스트를 돌리지 못했다")
        return 3
    cmd = [sys.executable, "-m", "pytest"]
    if r["mode"] == "all":
        cmd.append(TESTS.rstrip("/"))
    else:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("\n".join(r["tests"]) + "\n")
        cmd.append("@" + f.name)
    return subprocess.run(cmd + args.pytest_args, cwd=str(t.root)).returncode


def cmd_query(t, args):
    if args.feature:
        fid = args.feature
        if fid not in t.features:
            raise SystemExit("없는 기능: " + fid)
        direct_files = {node_file(n) for n in t.direct[fid]}
        out = dict(t.features[fid], id=fid, external=t.map["features"].get(fid, {}).get("external"),
                   direct=t.map["features"].get(fid, {}).get("direct", []),
                   indirect=sorted({node_file(n) for n in t.closure[fid]} - direct_files),
                   tests=[x["tid"] for x in t.tests_for(fid)])
    elif args.file:
        nodes = t.expand(args.file)
        if not nodes:
            raise SystemExit("없는 소스: " + args.file)
        d = sorted(f for f in t.features if nodes & t.direct[f])
        i = sorted(set(f for f in t.features if nodes & t.closure[f]) - set(d))
        rule = t.rule_for(args.file)
        out = {"source": args.file, "rule": rule, "direct": d, "indirect": i,
               "tests": sorted({x["tid"] for f in d + i for x in t.tests_for(f)})}
    else:
        hits = [x for x in t.tests if x["tid"] == args.test]
        if not hits:
            raise SystemExit("없는 테스트: " + args.test)
        out = hits[0]
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="매핑 · ID 검증")
    sub.add_parser("build", help="specs/traceability.md 다시 만들기")
    s = sub.add_parser("impact", help="git diff → 영향받는 기능 · 테스트")
    s.add_argument("--base", default="HEAD", help="견줄 기준(기본 HEAD = 커밋 안 한 변경)")
    s.add_argument("--files", nargs="+", help="git 대신 이 파일들이 바뀌었다고 보고 계산한다")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("run", help="검증 뒤 영향 범위 테스트 실행")
    s.add_argument("--base", default="HEAD")
    s.add_argument("--all", action="store_true", help="전체 회귀")
    s.add_argument("pytest_args", nargs="*", help="-- 뒤에 pytest 인자")
    s = sub.add_parser("query", help="매핑 조회(JSON)")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--feature")
    g.add_argument("--file")
    g.add_argument("--test")
    args = p.parse_args(argv)
    t = Trace(args.root)
    return {"check": cmd_check, "build": cmd_build, "impact": cmd_impact, "run": cmd_run, "query": cmd_query}[args.cmd](t, args)


if __name__ == "__main__":
    sys.exit(main())
