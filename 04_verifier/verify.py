#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify.py —— 「FastAPI + React · 跨端适配」题包 verifier（黑盒验收）

用法：
  python verify.py                         # 验证 ../02_初始_workspace（初始 → 应 FAIL）
  python verify.py --apply-patch ../03_参考解/reference.patch
  python verify.py --workspace PATH        # 指定被测工作区拷贝
  python verify.py --json out.json

设计原则：
  * 只看外部可观察行为：HTTP 状态码 / Content-Type / JSON 内容 / 视口实测（Playwright）。
  * 不 grep 源码，不绑定实现写法 —— 不同正确实现都 PASS；只修一半 / 裁剪缩放蒙混 → FAIL。

依赖：Python 3.9+ 标准库；bash、node/npm、python；Playwright（chromium）用于 K17–K20 浏览器检查。
退出码：0 = 全 PASS；1 = 有 FAIL；2 = 环境/前置错误。
"""
import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_WS = os.path.normpath(os.path.join(HERE, "..", "02_初始_workspace"))

SEED = [
    ("张伟", "pending"),
    ("李娜", "approved"),
    ("王强", "pending"),
]
SEED_NAMES = [s[0] for s in SEED]

RESULT = []


def ck(cid, name, ok, detail="", skip=False):
    st = "SKIP" if skip else ("PASS" if ok else "FAIL")
    RESULT.append({"id": cid, "name": name, "status": st, "detail": str(detail)[:500]})
    print("  [%s] %-5s %s%s" % (st, cid, name, ("  — " + str(detail)[:220]) if (detail and st != "PASS") else ""))
    return ok


def find_bash():
    cands = []
    if os.environ.get("VERIFY_BASH"):
        cands.append(os.environ["VERIFY_BASH"])
    if os.name != "nt":
        cands += ["/bin/bash", "/usr/bin/bash"]
    else:
        import glob as _glob
        cands += [r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe",
                  os.path.expandvars(r"%LOCALAPPDATA%\Programs\Git\bin\bash.exe")]
        g = shutil.which("git")
        if g:
            root = os.path.dirname(os.path.dirname(os.path.abspath(g)))
            cands += [os.path.join(root, "usr", "bin", "bash.exe"), os.path.join(root, "bin", "bash.exe")]
        cands += sorted(_glob.glob(r"D:\WorkBuddy\versions\*\resources\vendor\PortableGit\usr\bin\bash.exe"), reverse=True)
    for c in cands:
        if c and os.path.exists(c) and not (os.name == "nt" and "system32" in c.lower()):
            return c
    return None


def http(method, url, body=None, timeout=15):
    data = None
    headers = {"Accept": "*/*"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read()
    except Exception as e:  # noqa
        return 0, {}, repr(e).encode()


def start_server(bash, ws, port, log_path):
    env = dict(os.environ, PORT=str(port))
    kw = {}
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    logf = open(log_path, "ab")
    p = subprocess.Popen([bash, "scripts/start.sh"], cwd=ws, env=env, stdout=logf,
                         stderr=subprocess.STDOUT, **kw)
    return p, logf


def stop_server(p, logf=None):
    if p is not None and p.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else:
            try:
                os.killpg(os.getpgid(p.pid), signal.SIGTERM)
            except Exception:
                p.terminate()
        try:
            p.wait(timeout=10)
        except Exception:
            pass
    if logf:
        try:
            logf.close()
        except Exception:
            pass


def wait_health(base, timeout=45, proc=None):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc is not None and proc.poll() is not None:
            return False
        st, _, _ = http("GET", base + "/healthz", timeout=2)
        if st == 200:
            return True
        time.sleep(0.6)
    return False


def copy_workspace(src, dst):
    ign = shutil.ignore_patterns("node_modules", "dist", "static", "data", "__pycache__", "*.pyc",
                                 ".venv", ".venv*", "*.log", ".git")
    shutil.copytree(src, dst, ignore=ign)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default=DEFAULT_WS)
    ap.add_argument("--apply-patch", default=None)
    ap.add_argument("--port", type=int, default=8137)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    bash = find_bash()
    if not bash:
        print("FATAL: 找不到 bash")
        return 2
    for tool in ("node", "npm"):
        if not shutil.which(tool):
            print("FATAL: 找不到 %s" % tool)
            return 2
    if not os.path.isdir(a.workspace):
        print("FATAL: workspace 不存在: %s" % a.workspace)
        return 2

    tmp = tempfile.mkdtemp(prefix="verify19139_")
    ws = os.path.join(tmp, "ws")
    try:
        copy_workspace(a.workspace, ws)
        if a.apply_patch:
            g = os.path.join(a.workspace, ".git")
            if os.path.isdir(g) and not os.path.isdir(os.path.join(ws, ".git")):
                shutil.copytree(g, os.path.join(ws, ".git"))
            r = subprocess.run(["git", "apply", "--whitespace=nowarn", os.path.abspath(a.apply_patch)],
                               cwd=ws, capture_output=True, text=True)
            ck("K00", "参考解 patch 可干净应用（git apply）", r.returncode == 0, (r.stderr or r.stdout)[-200:])
            if r.returncode != 0:
                return fail_out(a)

        print("== deploy ==")
        r = subprocess.run([bash, "scripts/deploy.sh"], cwd=ws, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-6:]
        if not ck("K01", "bash scripts/deploy.sh 成功（exit 0）", r.returncode == 0, " | ".join(tail)):
            return fail_out(a)

        base = "http://127.0.0.1:%d" % a.port
        statuses = []
        log1 = os.path.join(tmp, "server1.log")
        p, f = start_server(bash, ws, a.port, log1)
        up = wait_health(base, 45, p)
        ck("K02", "/healthz 200 且服务 45s 内可用", up, "" if up else "服务未起来")
        if not up:
            stop_server(p, f)
            try:
                print(open(log1, encoding="utf-8", errors="replace").read()[-1500:])
            except Exception:
                pass
            return fail_out(a)

        def g(method, path, body=None):
            st, hd, b = http(method, base + path, body)
            statuses.append((method, path, st))
            return st, hd, b

        try:
            # K03 index html + viewport
            st, hd, b = g("GET", "/")
            html = b.decode("utf-8", "replace")
            ct = hd.get("content-type", "")
            m = re.search(r'<meta[^>]+name="viewport"[^>]+content="([^"]*)"', html)
            vp = m.group(1) if m else ""
            vp_ok = ("width=device-width" in vp.replace(" ", "")) and ("width=1024" not in vp)
            ck("K03", "GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）",
               st == 200 and "text/html" in ct and 'id="root"' in html and vp_ok,
               {"status": st, "ct": ct, "viewport": vp})

            # K04 JS assets
            srcs = re.findall(r'<script[^>]+src="([^"]+)"', html)
            js_ok, js_detail = bool(srcs), []
            for s in srcs:
                u = s if s.startswith("http") else base + (s if s.startswith("/") else "/" + s)
                st2, hd2, b2 = http("GET", u)
                is_js = "javascript" in hd2.get("content-type", "") and not b2.lstrip().startswith(b"<")
                js_detail.append((s, st2, hd2.get("content-type", ""), is_js))
                if not (st2 == 200 and is_js):
                    js_ok = False
            ck("K04", "index.html 引用的 JS 资源 200 且是 JS（不是 HTML）", js_ok and len(srcs) > 0, js_detail)

            # K05 api list
            st, hd, b = g("GET", "/api/requests")
            is_json = "json" in hd.get("content-type", "")
            try:
                rows = json.loads(b.decode("utf-8")) if st == 200 else None
            except Exception:
                rows = None
            ck("K05", "GET /api/requests → 200 JSON 数组", st == 200 and is_json and isinstance(rows, list),
               {"status": st, "ct": hd.get("content-type", ""), "len": (len(rows) if isinstance(rows, list) else None)})

            # K06 seeds
            titles = [r.get("applicant") for r in (rows or []) if isinstance(r, dict)]
            ck("K06", "初始列表含 3 条种子（张伟/李娜/王强）", all(s in titles for s in SEED_NAMES), titles[:10])

            # K07 filter pending
            st, hd, b = g("GET", "/api/requests?status=pending")
            try:
                pend = json.loads(b.decode("utf-8")) if st == 200 else None
            except Exception:
                pend = None
            expect_pend = [r for r in (rows or []) if r.get("status") == "pending"]
            ok_p = isinstance(pend, list) and all(r.get("status") == "pending" for r in pend) and len(pend) == len(expect_pend) and len(pend) == 2
            ck("K07", "GET /api/requests?status=pending 只返回待审批（2 条）", ok_p,
               {"got": (len(pend) if isinstance(pend, list) else None), "expect": len(expect_pend)})

            # K08 filter approved
            st, hd, b = g("GET", "/api/requests?status=approved")
            try:
                appr = json.loads(b.decode("utf-8")) if st == 200 else None
            except Exception:
                appr = None
            ck("K08", "GET /api/requests?status=approved 只返回已通过（1 条）",
               isinstance(appr, list) and len(appr) == 1 and appr[0].get("status") == "approved",
               {"got": (len(appr) if isinstance(appr, list) else None)})

            # K09 create
            new_name = "验收新人-%d" % int(time.time())
            st, hd, b = g("POST", "/api/requests", {
                "applicant": new_name, "from_city": "洛阳", "to_city": "西安",
                "purpose": "跨端验收", "amount": 666})
            try:
                created = json.loads(b.decode("utf-8")) if st == 201 else None
            except Exception:
                created = None
            st2, hd2, b2 = g("GET", "/api/requests")
            try:
                rows2 = json.loads(b2.decode("utf-8")) if st2 == 200 else []
            except Exception:
                rows2 = []
            ok_c = st == 201 and isinstance(created, dict) and created.get("applicant") == new_name
            ok_l = any(r.get("applicant") == new_name for r in rows2) and len(rows2) == len(rows or []) + 1
            ck("K09", "POST /api/requests → 201 且列表 +1", ok_c and ok_l, {"post": st, "len": len(rows2)})

            # K10 patch status
            st, hd, b = g("PATCH", "/api/requests/%s" % (created or {}).get("id", 0), {"status": "approved"})
            try:
                patched = json.loads(b.decode("utf-8")) if st == 200 else None
            except Exception:
                patched = None
            ck("K10", "PATCH /api/requests/{id} 改 status → 200 且生效",
               st == 200 and isinstance(patched, dict) and patched.get("status") == "approved",
               {"status": st, "body": str(patched)[:120]})

            # K11 validation 422 / 404
            st, hd, b = g("PATCH", "/api/requests/%s" % (created or {}).get("id", 0), {"status": "bogus"})
            st2, hd2, b2 = g("GET", "/api/requests/999999")
            ck("K11", "非法 status → 422；不存在的 id → 404", st == 422 and st2 == 404, {"422": st, "404": st2})

            # K12 api 404 json
            st, hd, b = g("GET", "/api/no-such-route-xyz")
            ck("K12", "未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）",
               st == 404 and "json" in hd.get("content-type", ""), {"status": st, "ct": hd.get("content-type", "")})

            # K13 spa fallback
            st, hd, b = g("GET", "/requests/42")
            ck("K13", "前端路由 /requests/42 → 200 HTML（SPA 回退可用）",
               st == 200 and "text/html" in hd.get("content-type", "") and b'id="root"' in b, {"status": st})

            # stop #1 -> restart
            stop_server(p, f)
            time.sleep(1.5)
            log2 = os.path.join(tmp, "server2.log")
            p2, f2 = start_server(bash, ws, a.port, log2)
            up2 = wait_health(base, 45, p2)
            ck("K14", "服务重启后可用（第二次 /healthz 200）", up2, "")
            if up2:
                st, hd, b = g("GET", "/api/requests")
                try:
                    rows3 = json.loads(b.decode("utf-8")) if st == 200 else []
                except Exception:
                    rows3 = []
                names3 = [r.get("applicant") for r in rows3]
                ck("K15", "重启后新建申请仍在（SQLite 持久化）", new_name in names3, {"len": len(names3)})
                ck("K16", "重启不重复写种子（总数不变）", len(names3) == len(rows2),
                   {"after": len(names3), "before": len(rows2)})

            # ---- K17-K20: Playwright 双视口实测 ----
            try:
                from playwright.sync_api import sync_playwright
            except ImportError:
                for cid, nm in (("K17", "[手机 390×844] 页面无横向滚动且内容不越界"),
                                ("K18", "[手机] 触控目标 ≥44px 且主要按钮可点"),
                                ("K19", "[手机] 标签页筛选生效 + 表单可提交新增"),
                                ("K20", "[桌面 1280×800] 不回退：3 条种子/筛选/表单正常")):
                    ck(cid, nm, True, "SKIP: pip install playwright", skip=True)
            else:
                mobile = {"width": 390, "height": 844}
                desktop = {"width": 1280, "height": 800}
                with sync_playwright() as pw:
                    br = pw.chromium.launch()

                    # ---- mobile ----
                    ctx = br.new_context(viewport=mobile, is_mobile=True, has_touch=True,
                                         device_scale_factor=2)
                    pg = ctx.new_page()
                    errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.goto(base + "/", wait_until="networkidle")
                    pg.wait_for_timeout(1200)

                    # 手机 390×844：布局视口必须等于设备宽度（写死 width=1024 时 innerWidth=1024）
                    m1 = pg.evaluate("""() => {
                        const de = document.documentElement;
                        const over = [];
                        document.querySelectorAll('*').forEach(el => {
                            const r = el.getBoundingClientRect();
                            if (r.width > 0 && r.right > window.innerWidth + 1.5) {
                                over.push((el.tagName + '.' + (el.className || '')).slice(0, 40) + ':' + Math.round(r.right));
                            }
                        });
                        return {sw: de.scrollWidth, iw: window.innerWidth,
                                bodySw: document.body.scrollWidth, over: over.slice(0, 6)};
                    }""")
                    no_hscroll = m1["sw"] <= m1["iw"] + 1
                    vp_ok2 = m1["iw"] <= 420
                    ck("K17", "[手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界",
                       no_hscroll and not m1["over"] and vp_ok2,
                       {"scrollWidth": m1["sw"], "innerWidth": m1["iw"], "overflowing": m1["over"]})

                    # K18: 触控目标 ≥44px（主要按钮）+ 可见可点
                    t1 = pg.evaluate("""() => {
                        const sel = ['[data-testid=submit]', '[data-testid=tab-all]', '[data-testid=tab-pending]',
                                     '[data-testid=tab-approved]', '[data-testid=tab-rejected]',
                                     '[data-testid^=approve-]', '[data-testid^=reject-]'];
                        const bad = [];
                        let n = 0;
                        sel.forEach(s => {
                            document.querySelectorAll(s).forEach(b => {
                                const r = b.getBoundingClientRect();
                                if (r.width === 0 || r.height === 0) return;
                                n++;
                                if (r.height < 43.5) bad.push((b.getAttribute('data-testid') || s) + ':' + Math.round(r.height));
                            });
                        });
                        return {n, bad};
                    }""")
                    ck("K18", "[手机] 主要按钮触控高度 ≥44px", t1["n"] >= 4 and not t1["bad"],
                       {"count": t1["n"], "too_small": t1["bad"]})

                    # K19: mobile 标签页筛选 + 表单提交（筛选的期望条数现取，不写死 2）
                    stm, _, bm = http("GET", base + "/api/requests?status=pending")
                    try:
                        exp_pend_m = json.loads(bm.decode("utf-8"))
                    except Exception:
                        exp_pend_m = []
                    exp_names_m = [r.get("applicant") for r in exp_pend_m]
                    mob_name = "手机端新增-%d" % int(time.time() % 100000)
                    try:
                        pg.click('[data-testid=tab-pending]', timeout=8000)
                        pg.wait_for_timeout(600)
                        pend_txt = pg.inner_text("body")
                        pend_rows = pg.locator('[data-testid^=row-]').count()
                        pend_ok_m = (pend_rows == len(exp_names_m)
                                     and all(n in pend_txt for n in exp_names_m)
                                     and "李娜" not in pend_txt)
                        pg.click('[data-testid=tab-all]', timeout=8000)
                        pg.wait_for_timeout(500)
                        pg.fill('[data-testid=f-applicant]', mob_name, timeout=8000)
                        pg.fill('[data-testid=f-from]', "郑州", timeout=8000)
                        pg.fill('[data-testid=f-to]', "武汉", timeout=8000)
                        pg.fill('[data-testid=f-purpose]', "跨端验收", timeout=8000)
                        pg.fill('[data-testid=f-amount]', "500", timeout=8000)
                        pg.click('[data-testid=submit]', timeout=8000)
                        pg.wait_for_timeout(900)
                        body_after = pg.inner_text("body")
                        err_block = pg.locator('[data-testid=error]').count()
                        ck("K19", "[手机] 标签页筛选与接口一致 + 表单提交新增成功",
                           pend_ok_m and mob_name in body_after and err_block == 0,
                           {"pending_rows": pend_rows, "expect": len(exp_names_m),
                            "new_visible": (mob_name in body_after), "err_block": err_block})
                    except Exception as e:
                        ck("K19", "[手机] 标签页筛选与接口一致 + 表单提交新增成功", False,
                           "手机端交互失败：" + str(e)[:160])
                    ctx.close()

                    # ---- desktop ----
                    ctx2 = br.new_context(viewport=desktop)
                    pg2 = ctx2.new_page()
                    pg2.goto(base + "/", wait_until="networkidle")
                    pg2.wait_for_timeout(1000)
                    try:
                        d0 = pg2.inner_text("body")
                        d_rows = pg2.locator('[data-testid^=row-]').count()
                        stp, _, bp = http("GET", base + "/api/requests?status=pending")
                        try:
                            exp_pend = json.loads(bp.decode("utf-8"))
                        except Exception:
                            exp_pend = []
                        exp_pnames = [r.get("applicant") for r in exp_pend]
                        pg2.click('[data-testid=tab-pending]', timeout=8000)
                        pg2.wait_for_timeout(600)
                        d_pend_rows = pg2.locator('[data-testid^=row-]').count()
                        d_pend_txt = pg2.inner_text("body")
                        pend_ok = (d_pend_rows == len(exp_pnames) and all(n in d_pend_txt for n in exp_pnames)
                                   and "李娜" not in d_pend_txt)
                        ok_d = (all(s in d0 for s in SEED_NAMES) and d_rows >= 3 and pend_ok
                                and pg2.locator('[data-testid=error]').count() == 0)
                        ck("K20", "[桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块", ok_d,
                           {"rows": d_rows, "pending_rows": d_pend_rows, "expect_pending": len(exp_pnames)})
                    except Exception as e:
                        ck("K20", "[桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块", False,
                           "桌面端交互失败：" + str(e)[:160])
                    ctx2.close()
                    br.close()

            # K21 no 5xx
            five = [x for x in statuses if x[2] >= 500 or x[2] == 0]
            ck("K21", "全流程未出现 5xx / 连接错误", not five, five[:5])

        finally:
            stop_server(p, f)
            stop_server(locals().get("p2"), locals().get("f2"))

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return fail_out(a)


def fail_out(a):
    total = len(RESULT)
    passed = sum(1 for x in RESULT if x["status"] == "PASS")
    failed = [x for x in RESULT if x["status"] == "FAIL"]
    print("\n== 汇总：%d 项，PASS %d / FAIL %d ==" % (total, passed, len(failed)))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(RESULT, f, ensure_ascii=False, indent=1)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
