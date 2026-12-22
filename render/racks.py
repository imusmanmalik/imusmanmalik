"""Render assets/racks-{light,dark}.svg and the upstream table in README.md.

Device LEDs and table rows come from the live state of the pull requests, so
the diagram and the table always agree. A hand-written entry in racks.yaml
places a pull request with its own text. Every other open or merged upstream
pull request goes to the first device whose repos pattern matches, or to
"Other upstream work" when none does.
"""

import fnmatch
import os
import re
import sys

import yaml

from common import LOGIN, ROOT, THEMES, Fonts, graphql, write_svg

TABLE_HEADING = "## Upstream contributions"
OTHER = "Other upstream work"
TITLE_MAX = 120
# Leading emoji, ":bug:" codes, and one-word prefixes such as "fix(hostsensor): " or "libovsdb/ops: ".
TITLE_PREFIX = re.compile(r"^(?:[^\w\s\x00-\x7f]+\s*|:[a-z0-9_+-]+:\s*|[\w./-]+(?:\([^)]*\))?!?:\s+)+")
# Release branch backports repeat a pull request that already has its own row.
CHERRY_PICK = re.compile(r"^(?:\[[^\]]*\]\s*)?(?:automated )?cherry[- ]pick of ", re.IGNORECASE)

SIZES = {
    "dev": ("sans-med", 13.5, 0),
    "sub": ("sans", 12, 0),
    "host": ("mono-med", 12, 0),
    "spine": ("mono-med", 13.5, 0),
    "cnt": ("mono-med", 12, 0),
    "cap": ("sans-med", 12.5, 0),
    "plate": ("sans", 12.5, 0),
    "small": ("sans", 12, 0),
    "legend": ("sans", 12.5, 0),
}

W = 960
MARGIN = 20
RACK_W = 296
RACK_GAP = (W - 2 * MARGIN - 3 * RACK_W) / 2
CENTRAL_Y = 34
CENTRAL_H = 62
CENTRAL_X0 = 190
CENTRAL_X1 = W - 170
SPINE_Y = 150
SPINE_H = 40
SPINE_W = 220
RACK_TOP = 266
RAIL = 12
LEAF_H = 30
LEAF_PORTS = 7
DEV_H = 38
DEV_GAP = 4
PLATE_H = 26
INNER_W = RACK_W - 2 * (RAIL + 4)
LEAF_W = (INNER_W - DEV_GAP) / 2
SPINES = [W / 2 - SPINE_W / 2 - 150, W / 2 - SPINE_W / 2 + 150]
# One spine-leaf link fails for 4s every 24s; ECMP keeps the leaf on the other spine.
FAILING_LINK = (0, 2)


def load_config():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "racks.yaml")) as fh:
        return yaml.safe_load(fh)


def pr_states(urls):
    states = {}
    urls = sorted(set(urls))
    for start in range(0, len(urls), 50):
        chunk = urls[start:start + 50]
        fields = "".join(
            f'p{i}: resource(url: "{url}") {{ ... on PullRequest {{ state }} }} ' for i, url in enumerate(chunk)
        )
        data = graphql(f"query {{ {fields} }}")
        for i, url in enumerate(chunk):
            node = data[f"p{i}"]
            if node is None:
                raise RuntimeError(f"{url} not found")
            states[url] = node["state"]
    return states


def upstream_prs():
    query = """
    query($q: String!, $after: String) {
      search(query: $q, type: ISSUE, first: 100, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          ... on PullRequest {
            url state title
            repository { nameWithOwner }
            labels(first: 50) { nodes { name } }
          }
        }
      }
    }"""
    prs = []
    after = None
    while True:
        q = f"author:{LOGIN} is:pr -user:{LOGIN} is:public sort:created-desc"
        data = graphql(query, {"q": q, "after": after})["search"]
        for node in data["nodes"]:
            if node:
                prs.append({
                    "url": node["url"],
                    "state": node["state"],
                    "title": node["title"],
                    "repo": node["repository"]["nameWithOwner"],
                    "labels": {label["name"] for label in node["labels"]["nodes"]},
                })
        if not data["pageInfo"]["hasNextPage"]:
            return prs
        after = data["pageInfo"]["endCursor"]


def pr_urls(racks):
    return [pr["url"] for r in racks for d in r["devices"] for pr in d.get("prs", [])]


def device_patterns(racks):
    """Return (pattern, labels, device) with label rules first, then exact repos, then globs."""
    rules = []
    for rack in racks:
        for device in rack["devices"]:
            for entry in device.get("repos", []):
                if isinstance(entry, str):
                    entry = {"repo": entry}
                rules.append((entry["repo"], set(entry.get("labels", [])), device))
    return sorted(rules, key=lambda rule: (not rule[1], "*" in rule[0]))


def match_device(pr, rules):
    for pattern, labels, device in rules:
        if fnmatch.fnmatchcase(pr["repo"], pattern) and (not labels or labels & pr["labels"]):
            return device
    return None


def auto_change(pr):
    title = TITLE_PREFIX.sub("", pr["title"].strip())
    title = title[:1].upper() + title[1:]
    # Upstream maintainers can edit titles, so nothing in one may become a link, image or tag.
    title = title[:TITLE_MAX].rstrip()
    title = re.sub(r"([\\`*_{}\[\]()#!|~])", r"\\\1", title)
    title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"[{title}]({{url}})"


def place_upstream(racks, ignored, upstream):
    known = set(pr_urls(racks)) | set(ignored)
    rules = device_patterns(racks)
    states = {}
    other = []
    for pr in upstream:
        if pr["url"] in known or pr["state"] == "CLOSED" or CHERRY_PICK.match(pr["title"]):
            continue
        states[pr["url"]] = pr["state"]
        entry = {"url": pr["url"], "change": auto_change(pr), "repo": pr["repo"]}
        device = match_device(pr, rules)
        if device is None:
            other.append(entry)
        else:
            entry["change"] += f" in {pr['repo']}"
            device.setdefault("prs", []).append(entry)
    return states, other


def device_leds(device, states):
    merged = sum(states[pr["url"]] == "MERGED" for pr in device.get("prs", []))
    opened = sum(states[pr["url"]] == "OPEN" for pr in device.get("prs", [])) + len(device.get("posted", []))
    leds = []
    if merged:
        leds.append(("merged", merged))
    if opened:
        leds.append(("open", opened))
    if device.get("maintains"):
        leds.append(("own", None))
    return leds


def rack_x(i):
    return MARGIN + i * (RACK_W + RACK_GAP)


def spine_port(sx, p):
    return sx + SPINE_W - 14 - (12 - p) * 9


def leaf_port(lx, p):
    return lx + LEAF_W - 10 - (LEAF_PORTS - p) * 7.5


def build_svg(theme, fonts, racks, states):
    c = THEMES[theme]
    slots = max(len(r["devices"]) for r in racks)
    rack_h = LEAF_H + DEV_GAP + slots * (DEV_H + DEV_GAP) + PLATE_H + 20
    height = RACK_TOP + rack_h + 110
    out = []
    overflow = []

    def text(style, s, x, y, cls, anchor="start"):
        frag, width = fonts.text(style, s, x, y, cls, anchor)
        out.append(frag)
        return width

    # Central plane: the only place that accepts pushes. Racks pull from it.
    cw = text("cap", "Central plane", MARGIN, 20, "ink")
    text("small", "builds, signs and publishes. Racks pull, never push.", MARGIN + cw + 10, 20, "muted")
    out.append(f'<rect x="{CENTRAL_X0 + .5}" y="{CENTRAL_Y + .5}" width="{CENTRAL_X1 - CENTRAL_X0 - 1}" height="{CENTRAL_H - 1}" rx="4" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>')
    items = [("Git", "GitLab"), ("CI/CD", "GitLab CI  Tekton"), ("OCI registry", "Harbor  Cosign"), ("Identity", "Keycloak  SSO  MFA")]
    item_w = (CENTRAL_X1 - CENTRAL_X0 - 20 - 8 * (len(items) - 1)) / len(items)
    for n, (name, sub) in enumerate(items):
        bx = CENTRAL_X0 + 10 + n * (item_w + 8)
        out.append(f'<rect x="{bx + .5}" y="{CENTRAL_Y + 10.5}" width="{item_w - 1}" height="{CENTRAL_H - 21}" rx="2" fill="{c["cell"]}" stroke="{c["line"]}"/>')
        text("dev", name, bx + 10, CENTRAL_Y + 27, "ink")
        if text("sub", sub, bx + 10, CENTRAL_Y + 43, "muted") > item_w - 16:
            overflow.append(f"central {name}")
    ay = CENTRAL_Y + CENTRAL_H / 2
    text("cap", "Engineers", MARGIN, ay - 2, "ink")
    if text("small", "SSO, MFA, zero trust", MARGIN, ay + 15, "muted") > CENTRAL_X0 - MARGIN - 44:
        overflow.append("engineers caption")
    ax0, ax1 = CENTRAL_X0 - 36, CENTRAL_X0 - 4
    out.append(f'<line x1="{ax0}" y1="{ay}" x2="{ax1 - 5}" y2="{ay}" stroke="{c["muted"]}" stroke-width="1.5"/>')
    out.append(f'<path d="M{ax1 - 6},{ay - 4} L{ax1},{ay} L{ax1 - 6},{ay + 4} Z" fill="{c["muted"]}"/>')
    text("small", "push", (ax0 + ax1) / 2, ay - 7, "faint", "middle")
    text("small", "Signed artifacts", W - MARGIN, ay - 2, "muted", "end")
    text("small", "flow down only", W - MARGIN, ay + 15, "muted", "end")

    # Pull-only links from the central plane into the fabric; packets only move down.
    for k, sx in enumerate(SPINES):
        px = sx + SPINE_W / 2
        y0, y1 = CENTRAL_Y + CENTRAL_H, SPINE_Y
        out.append(f'<line x1="{px}" y1="{y0}" x2="{px}" y2="{y1}" stroke="{c["link"]}" stroke-dasharray="4 3"/>')
        for j in range(2):
            out.append(
                f'<circle class="pkt" r="2.2" opacity=".75" fill="{c["muted"]}">'
                f'<animateMotion dur="2.4s" begin="-{(j * 1.2 + k * 0.6):.1f}s" repeatCount="indefinite" path="M{px},{y0} L{px},{y1}"/></circle>'
            )
    text("small", "pull only", W / 2, (CENTRAL_Y + CENTRAL_H + SPINE_Y) / 2 + 4, "faint", "middle")

    fy = SPINE_Y + 14
    text("cap", "Fabric", MARGIN, fy, "ink")
    for n, line in enumerate(("leaf-spine, eBGP unnumbered", "EVPN-VXLAN, ECMP")):
        if text("small", line, MARGIN, fy + 17 + n * 16, "muted") > SPINES[0] - MARGIN - 12:
            overflow.append("fabric caption")
    for n, line in enumerate(("Racks show roles,", "not failure domains")):
        text("small", line, W - MARGIN, fy + n * 16, "faint", "end")

    leaf_xs = []
    for i in range(3):
        ix = rack_x(i) + RAIL + 4
        leaf_xs += [ix, ix + LEAF_W + DEV_GAP]

    links = []
    for s_i, sx in enumerate(SPINES):
        for l_i, lx in enumerate(leaf_xs):
            x1, y1 = spine_port(sx, l_i) + 3, SPINE_Y + SPINE_H
            x2, y2 = leaf_port(lx, LEAF_PORTS - 2 + s_i) + 2.5, RACK_TOP + 8
            links.append(((s_i, l_i), x1, y1, x2, y2))
            out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["link"]}"/>')
    for n, sx in enumerate(SPINES, 1):
        out.append(f'<rect x="{sx + .5}" y="{SPINE_Y + .5}" width="{SPINE_W - 1}" height="{SPINE_H - 1}" rx="3" fill="{c["cell"]}" stroke="{c["line"]}"/>')
        text("spine", f"spine-{n}", sx + 14, SPINE_Y + 25, "ink")
        for p in range(12):
            fill = c["led"] if p < len(leaf_xs) else c["line"]
            out.append(f'<rect x="{spine_port(sx, p)}" y="{SPINE_Y + 17}" width="6" height="5" fill="{fill}"/>')

    timing = 'dur="24s" repeatCount="indefinite" keyTimes="0;.80;.81;.97;1"'
    for key, x1, y1, x2, y2 in links:
        failing = key == FAILING_LINK
        k = key[0] * len(leaf_xs) + key[1]
        for direction, (a, b) in enumerate((((x1, y1), (x2, y2)), ((x2, y2), (x1, y1)))):
            dur = 3.2 + (k % 3) * 0.7
            begin = (k * 0.55 + direction * 1.6) % dur
            fade = f'<animate attributeName="opacity" values=".75;.75;0;0;.75" {timing}/>' if failing else ""
            # Negative begin puts each packet mid-link on the first frame.
            out.append(
                f'<circle class="pkt" r="2.2" opacity=".75" fill="{c["muted"]}">'
                f'<animateMotion dur="{dur:.1f}s" begin="-{begin:.2f}s" repeatCount="indefinite" path="M{a[0]},{a[1]} L{b[0]},{b[1]}"/>'
                f"{fade}</circle>"
            )
        if failing:
            show = f'<animate attributeName="opacity" values="0;0;1;1;0" {timing}/>'
            out.append(f'<line class="pkt" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["sec"]}" stroke-width="1.5" stroke-dasharray="3 3" opacity="0">{show}</line>')
            sp = spine_port(SPINES[key[0]], key[1])
            out.append(f'<rect class="pkt" x="{sp}" y="{SPINE_Y + 17}" width="6" height="5" fill="{c["sec"]}" opacity="0">{show}</rect>')
            lp = leaf_port(leaf_xs[key[1]], LEAF_PORTS - 2 + key[0])
            out.append(f'<rect class="pkt" x="{lp}" y="{RACK_TOP + 20}" width="5" height="5" fill="{c["sec"]}" opacity="0">{show}</rect>')

    for i, rack in enumerate(racks):
        x = rack_x(i)
        y = RACK_TOP
        devices = rack["devices"]
        out.append(f'<rect x="{x + .5}" y="{y + .5}" width="{RACK_W - 1}" height="{rack_h - 1}" rx="4" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>')
        for rx in (x + 6, x + RACK_W - 6):
            out.append(f'<line x1="{rx}" y1="{y + 8}" x2="{rx}" y2="{y + rack_h - 8}" stroke="{c["faint"]}" stroke-dasharray="1 5" stroke-linecap="round"/>')
        ix = x + RAIL + 4
        cy = y + 8

        # Two top-of-rack leaves; every host is dual-homed.
        for n in (1, 2):
            lx = leaf_xs[i * 2 + n - 1]
            out.append(f'<rect x="{lx + .5}" y="{cy + .5}" width="{LEAF_W - 1}" height="{LEAF_H - 1}" rx="2" fill="{c["cell"]}" stroke="{c["line"]}"/>')
            text("host", f"leaf-{rack['id'].lower()}{n}", lx + 10, cy + 19.5, "ink")
            for p in range(LEAF_PORTS):
                if p >= LEAF_PORTS - 2:
                    port = f'fill="{c["led"]}"'
                elif p < len(devices):
                    port = f'fill="{c["led"]}" opacity=".45"'
                else:
                    port = f'fill="{c["line"]}"'
                out.append(f'<rect x="{leaf_port(lx, p)}" y="{cy + 12}" width="5" height="5" {port}/>')
        cy += LEAF_H + DEV_GAP

        for slot in range(slots):
            if slot >= len(devices):
                out.append(f'<rect x="{ix + .5}" y="{cy + .5}" width="{INNER_W - 1}" height="{DEV_H - 1}" rx="2" fill="{c["blank"]}" stroke="{c["line"]}" stroke-dasharray="2 3"/>')
                cy += DEV_H + DEV_GAP
                continue
            device = devices[slot]
            out.append(f'<rect x="{ix + .5}" y="{cy + .5}" width="{INNER_W - 1}" height="{DEV_H - 1}" rx="2" fill="{c["cell"]}" stroke="{c["line"]}"/>')
            if device.get("security"):
                out.append(f'<rect x="{ix + 1}" y="{cy + 1}" width="3" height="{DEV_H - 2}" fill="{c["sec"]}"/>')
            name_w = text("dev", device["name"], ix + 12, cy + 16, "ink")
            tools_w = text("sub", device["tools"], ix + 12, cy + 31.5, "muted")

            lx = ix + INNER_W - 12
            if device.get("pull"):
                lx -= text("cnt", "pull", lx, cy + 15.5, "muted", "end") + 6
                out.append(f'<line x1="{lx - 3.5}" y1="{cy + 6}" x2="{lx - 3.5}" y2="{cy + 13}" stroke="{c["muted"]}" stroke-width="1.5"/>')
                out.append(f'<path d="M{lx - 7.5},{cy + 11} L{lx - 3.5},{cy + 16} L{lx + .5},{cy + 11} Z" fill="{c["muted"]}"/>')
                lx -= 7 + 10
            for kind, count in reversed(device_leds(device, states)):
                if count is not None:
                    lx -= text("cnt", str(count), lx, cy + 15.5, "ink", "end") + 5
                if kind == "open":
                    out.append(f'<rect x="{lx - 6.5}" y="{cy + 8.5}" width="6" height="6" fill="none" stroke="{c["led"]}"/>')
                else:
                    out.append(f'<rect x="{lx - 7}" y="{cy + 8}" width="7" height="7" fill="{c["led" if kind == "merged" else "own"]}"/>')
                lx -= 7 + 10
            if ix + 12 + name_w + 12 > lx + 10 or ix + 12 + tools_w > ix + INNER_W - 10:
                overflow.append(device["name"])
            cy += DEV_H + DEV_GAP

        py = y + rack_h - 8 - PLATE_H
        out.append(f'<line x1="{ix}" y1="{py - 1}" x2="{ix + INNER_W}" y2="{py - 1}" stroke="{c["line"]}"/>')
        pw = text("cap", f"Rack {rack['id']}", ix + 2, py + 18, "ink")
        text("plate", rack["role"], ix + 2 + pw + 8, py + 18, "muted")

    oy = RACK_TOP + rack_h + 18
    centers = [rack_x(i) + RACK_W / 2 for i in range(3)]
    out.append(f'<line x1="{centers[0]}" y1="{oy}" x2="{centers[-1]}" y2="{oy}" stroke="{c["faint"]}" stroke-dasharray="4 4"/>')
    for bx in centers:
        out.append(f'<line x1="{bx}" y1="{RACK_TOP + rack_h}" x2="{bx}" y2="{oy}" stroke="{c["faint"]}" stroke-dasharray="4 4"/>')
    ow = text("cap", "Out of band", MARGIN, oy + 26, "ink")
    text("small", "BMC, Redfish, IPMI, serial console", MARGIN + ow + 10, oy + 26, "muted")

    ly = oy + 58
    lx = MARGIN
    for kind, label in (("merged", "Merged upstream"), ("open", "In review"), ("own", "Maintainer"), ("sec", "Security work")):
        if kind == "open":
            out.append(f'<rect x="{lx + .5}" y="{ly - 7.5}" width="6" height="6" fill="none" stroke="{c["led"]}"/>')
        elif kind == "sec":
            out.append(f'<rect x="{lx + 2}" y="{ly - 10}" width="3" height="11" fill="{c["sec"]}"/>')
        else:
            out.append(f'<rect x="{lx}" y="{ly - 8}" width="7" height="7" fill="{c["led" if kind == "merged" else "own"]}"/>')
        lx += 14 + text("legend", label, lx + 14, ly, "muted") + 28
    text("legend", "Built for KRITIS, NIS2, ISO 27001 and BSI IT-Grundschutz", W - MARGIN, ly, "muted", "end")

    style = (
        f".ink{{fill:{c['ink']}}}.muted{{fill:{c['muted']}}}.faint{{fill:{c['faint']}}}"
        "@media (prefers-reduced-motion:reduce){.pkt{display:none}}"
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height:.0f}" width="{W}" height="{height:.0f}" role="img" aria-labelledby="t d">'
        '<title id="t">Private cloud with a central plane and three racks: control plane, compute, storage</title>'
        '<desc id="d">A central plane with GitLab, CI/CD, a Harbor OCI registry and Keycloak accepts pushes from engineers through SSO and zero trust access. '
        "Racks pull from it, never push, and keep a local Git mirror and Harbor replica. A leaf-spine BGP fabric connects three racks. Control plane rack with Kubernetes, Cluster API, Metal3, Ironic, "
        "Argo CD, Flux, Kyverno, Sigstore, Vault, Keycloak, SPIFFE and OpenTelemetry. Compute rack with GPU nodes for vLLM and llm-d, KubeVirt, Firecracker, confidential VMs and containers with AMD SEV-SNP and Intel TDX, kubelet, "
        "OVN-Kubernetes, Cilium, Multus, Istio, Envoy, HAProxy, LoxiLB, BGP to the host with BIRD, Talos Linux and the Linux kernel with eBPF and IPsec. "
        "Storage rack with Ceph, Rook, CloudNativePG, Kafka, NATS, LINSTOR and Velero. Markers show upstream pull requests per component.</desc>"
        f"<style>{style}</style><defs>{fonts.defs_svg()}</defs>" + "".join(out) + "</svg>\n"
    )
    return svg, overflow


def table_rows(groups):
    """Return one row per change, with the group label on the first row of each group only."""
    rows = []
    for label, entries in groups:
        for n, cells in enumerate(entries):
            rows.append("| " + " | ".join([label if n == 0 else "", *cells]) + " |")
    return rows


def table_markdown(racks, states, other):
    merged = []
    pending = []

    def add_group(label, entries):
        done = []
        waiting = []
        for component, entry in entries:
            change = entry["change"].replace("{url}", entry["url"])
            if "where" in entry:
                waiting.append((component, change, f"<kbd>posted to {entry['where']}</kbd>"))
            elif states[entry["url"]] == "MERGED":
                done.append((component, change))
            elif states[entry["url"]] == "OPEN":
                waiting.append((component, change, "<kbd>in review</kbd>"))
        merged.append((label, done))
        pending.append((label, waiting))

    for rack in racks:
        add_group(f"**{rack['id']}** {rack['role']}", [
            (device["name"], entry)
            for device in rack["devices"]
            for entry in device.get("prs", []) + device.get("posted", [])
        ])
    add_group(f"**{OTHER}**", [(entry["repo"], entry) for entry in other])

    lines = [
        TABLE_HEADING,
        "",
        "My upstream work covers Kubernetes, KubeVirt, Talos Linux, OVN-Kubernetes, Ceph and the Linux kernel. "
        "The diagram is the platform I build, and each green marker in it is a change listed here. This table has the merged ones.",
        "",
        "| Rack | Component | What changed |",
        "| :-- | :-- | :-- |",
        *table_rows(merged),
        "",
    ]
    pending_rows = table_rows(pending)
    if pending_rows:
        lines += [
            "<details>",
            f"<summary>In review ({len(pending_rows)})</summary>",
            "",
            "| Rack | Component | What changed | State |",
            "| :-- | :-- | :-- | :-- |",
            *pending_rows,
            "",
            "</details>",
            "",
        ]
    return "\n".join([*lines, ""])


def update_readme(table):
    path = os.path.join(ROOT, "README.md")
    with open(path) as fh:
        readme = fh.read()
    start = readme.index(TABLE_HEADING)
    end = readme.index("\n## ", start + len(TABLE_HEADING)) + 1
    with open(path, "w") as fh:
        fh.write(readme[:start] + table + readme[end:])


def report_other(other):
    if not other:
        return
    lines = [f"- {entry['url']}" for entry in other]
    message = f"Pull requests under {OTHER}. Add their repo to a device in racks.yaml to place them in a rack:\n" + "\n".join(lines) + "\n"
    print(message)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as fh:
            fh.write(message)


def main():
    config = load_config()
    racks = config["racks"]
    states = pr_states(pr_urls(racks))
    auto_states, other = place_upstream(racks, config.get("ignored", []), upstream_prs())
    states.update(auto_states)
    for theme in THEMES:
        svg, overflow = build_svg(theme, Fonts(SIZES), racks, states)
        if overflow:
            sys.exit(f"text overflows its device: {', '.join(overflow)}")
        print(write_svg("racks", theme, svg))
    update_readme(table_markdown(racks, states, other))
    report_other(other)


if __name__ == "__main__":
    main()
