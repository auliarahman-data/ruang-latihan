#!/usr/bin/env python3
"""Membuat smp.html (Ruang Latihan SMP) dari index.html, dan menyaring paket SMP dari index.html.
Jalankan ulang setiap kali index.html berubah: python3 buat_smp_html.py <repo>"""
import sys, os
repo = sys.argv[1]
src = open(os.path.join(repo, "index.html"), encoding="utf-8").read()

def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:70], s.count(old))
    return s.replace(old, new)

# ---- index.html: paket halaman SMP tidak tampil di halaman kelas III ----
LOAD_OLD = "PAKETS = arr.filter(Boolean);"
if 'p.halaman !== "smp"' not in src:
    src2 = rep(src, LOAD_OLD, 'PAKETS = arr.filter(Boolean).filter(function (p) { return p.halaman !== "smp"; });')
    open(os.path.join(repo, "index.html"), "w", encoding="utf-8").write(src2)
else:
    src2 = src
base = src2.replace('PAKETS = arr.filter(Boolean).filter(function (p) { return p.halaman !== "smp"; });', LOAD_OLD)

h = base
h = rep(h, "<title>Ruang Latihan</title>", "<title>Ruang Latihan SMP</title>")
h = rep(h, '<div class="eyebrow">Kelas III SD/MI</div>\n        <h1>Ruang Latihan</h1>\n        <p>Pilih pelajaran dan paket, kerjakan, lalu lihat nilaimu.</p>',
        '<div class="eyebrow">Kelas VIII SMP/MTs</div>\n        <h1>Ruang Latihan SMP</h1>\n        <p>Satu topik sampai kuat: pelajari materinya, latihan, lalu cek pemahaman.</p>')
h = rep(h, LOAD_OLD, 'PAKETS = arr.filter(Boolean).filter(function (p) { return p.halaman === "smp"; });')

# CSS tambahan untuk kartu topik
h = rep(h, "\n</style>\n\n<div class=\"wrap\">", """\n.tp{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px;margin-bottom:14px;box-shadow:var(--shadow)}
.tp h3{font-size:20px;margin:0 2px 4px}.tp h3 small{display:block;font-family:var(--body);font-weight:700;font-size:13px;color:var(--muted);letter-spacing:.03em;text-transform:uppercase}
.tp .st{display:inline-block;font-size:13px;font-weight:800;border-radius:999px;padding:3px 10px;margin:4px 2px 10px}
.st.jalan{background:var(--warn-soft);color:var(--warn)}.st.kuat{background:var(--ok-soft);color:var(--ok)}.st.kunci{background:var(--bg);color:var(--muted)}
.steps{display:flex;flex-direction:column;gap:8px}
.stp{display:grid;grid-template-columns:40px 1fr;gap:10px;align-items:center;text-align:left;background:var(--bg);border:2px solid var(--line);border-radius:14px;padding:10px 12px;font:inherit;color:inherit;text-decoration:none;cursor:pointer;width:100%}
.stp:hover,.stp:focus-visible{border-color:var(--pri);outline:none}
.stp .k{width:40px;height:40px;border-radius:12px;background:var(--pri-soft);color:var(--pri);display:grid;place-items:center;font-family:var(--display);font-weight:800;font-size:20px}
.stp b{display:block;font-family:var(--display);font-size:17px;line-height:1.2}.stp small{display:block;color:var(--muted);font-size:14px}
.stp.done .k{background:var(--ok-soft);color:var(--ok)}.stp.off{opacity:.6;cursor:default}.stp.off:hover{border-color:var(--line)}
.stp .lnk{display:flex;gap:12px;flex-wrap:wrap;margin-top:2px}.stp .lnk a{color:var(--pri);font-weight:700;font-size:14px}
</style>\n\n<div class="wrap">""")

# Tidak ada tab folder di halaman SMP
h = rep(h, "function renderTabs() {", "function renderTabs() { $(\"homeTabs\").innerHTML = \"\"; return;")

# Beranda berbasis topik
start = h.index("function renderHome() {")
end = h.index('$("homeList").addEventListener("click"')
NEW_HOME = r'''function cekSelesai(p) { var s = statsFor(p.id); var l = lsGet("rl-sekali", {})[p.id]; return s.n ? s : (l != null ? { n: 1, last: l } : null); }
function renderHome() {
  renderTabs();
  var mapels = {};
  PAKETS.forEach(function (p) { if (p.uji) return; var key = p.mapel + "|" + p.bab + "|" + (p.noTopik || 0); (mapels[key] = mapels[key] || []).push(p); });
  var keys = Object.keys(mapels).sort(function (a, b) { var x = a.split("|"), y = b.split("|"); return x[0].localeCompare(y[0]) || (parseInt(x[1]) - parseInt(y[1])) || (parseInt(x[2]) - parseInt(y[2])); });
  var h = "", lastBab = "";
  if (!keys.length) h = '<div class="sec"><div class="empty"><b>Topik baru akan muncul di sini</b>Setiap topik berisi materi, latihan, dan cek pemahaman.</div></div>';
  keys.forEach(function (key) {
    var ps = mapels[key].sort(function (a, b) { return (a.langkah || a.paket) - (b.langkah || b.paket); }), p0 = ps[0];
    var babKey = p0.mapel + "|" + p0.bab;
    if (babKey !== lastBab) { if (lastBab) h += "</div>"; h += '<div class="sec"><h2><span class="dot" aria-hidden="true"></span>' + esc(p0.mapel) + " · Bab " + esc(p0.bab) + "</h2>"; lastBab = babKey; }
    var cek = ps.filter(function (p) { return p.jenis === "cek"; });
    var kuat = cek.some(function (p) { var c = cekSelesai(p); return c && c.last >= (p.ambang || 80); });
    var st = kuat ? '<span class="st kuat">Kuat</span>' : '<span class="st jalan">Sedang dipelajari</span>';
    h += '<div class="tp"><h3><small>' + esc(p0.judulBab) + "</small>Topik " + esc(p0.noTopik) + ": " + esc(p0.judulTopik || "") + "</h3>" + st + '<div class="steps">';
    var no = 0;
    if (p0.materi && p0.materi.length) {
      no++;
      h += '<div class="stp"><span class="k">' + no + '</span><span><b>Pelajari materinya dulu</b><small>Baca slide sampai habis dan jawab setiap "Pikirkan!" di kertas.</small><span class="lnk">' +
        p0.materi.map(function (m) { return '<a href="' + esc(m.url) + '" target="_blank" rel="noopener">' + esc(m.nama) + "</a>"; }).join("") + "</span></span></div>";
    }
    ps.forEach(function (p) {
      no++;
      var n = p.pg.length + p.isian.length, sub, cls = "stp", dis = false;
      if (p.jenis === "cek") {
        var c = cekSelesai(p);
        if (c) { cls += " done off"; dis = true; sub = "Sudah dikerjakan · nilai " + c.last + ". Cek hanya sekali."; }
        else if (p.terkunci) { cls += " off"; dis = true; sub = "Belum dibuka. Dibuka bila dibutuhkan, paling cepat sehari setelah cek pertama."; }
        else sub = n + " soal · hanya SEKALI · tanpa membuka materi";
      } else {
        var s = statsFor(p.id);
        sub = n + " soal · boleh diulang" + (s.n ? " · terakhir " + s.last + " (" + s.n + "×)" : "");
        if (s.n) cls += " done";
      }
      h += '<button class="' + cls + '" type="button" data-p="' + esc(p.id) + '"' + (dis ? " disabled" : "") + '><span class="k">' + no + "</span><span><b>" + esc(p.label) + "</b><small>" + esc(sub) + "</small></span></button>";
    });
    h += "</div></div>";
  });
  if (lastBab) h += "</div>";
  $("homeList").innerHTML = h;
}
'''
h = h[:start] + NEW_HOME + h[end:]
h = rep(h, '$("homeList").addEventListener("click", function (e) { var b = e.target.closest(".pkb"); if (b) location.hash = "#p/" + b.getAttribute("data-p"); });',
        '$("homeList").addEventListener("click", function (e) { var b = e.target.closest(".stp[data-p]"); if (b && !b.disabled) location.hash = "#p/" + b.getAttribute("data-p"); });')

# Judul kuis memakai topik
h = rep(h, '$("qTitle").textContent = (p.uji ? "" : p.judulBab + " · ") + paketLabel(p);',
        '$("qTitle").textContent = "Topik " + p.noTopik + " · " + p.label;')
h = rep(h, 'chips.push("Nilai maks. 100");', 'chips.push("Nilai maks. 100"); if (p.sekali) chips.push("Hanya sekali, tanpa membuka materi");')

# Pesan hasil: lugas untuk remaja; cek tidak bisa diulang
h = rep(h, '''  if (nilai >= 90) { stars = "⭐⭐⭐⭐⭐"; msg = "Luar biasa! MasyaAllah, hebat sekali!"; }
  else if (nilai >= 75) { stars = "⭐⭐⭐⭐"; msg = "Bagus! Tinggal sedikit lagi sempurna."; }
  else if (nilai >= 60) { stars = "⭐⭐⭐"; msg = "Kamu sudah berusaha. Ayo baca penjelasan soal yang salah."; }
  else { stars = "⭐⭐"; msg = "Tetap semangat! Baca lagi penjelasannya, lalu coba lagi besok."; }''',
'''  stars = "";
  if (p.sekali) { var ls = lsGet("rl-sekali", {}); ls[p.id] = nilai; lsSet("rl-sekali", ls); }
  if (p.jenis === "cek") msg = nilai >= (p.ambang || 80) ? "Topik ini sudah kuat. Baca pembahasan soal yang salah, lalu tunjukkan hasilnya ke orang tua." : "Topik ini belum kuat, dan itu wajar. Langkah berikutnya: materi penguatan yang fokus pada soal yang salah. Tunjukkan hasilnya ke orang tua.";
  else if (nilai >= 80) msg = "Bagus. Kalau sudah yakin, lanjut ke cek pemahaman (sebaiknya besok).";
  else msg = "Baca pembahasan soal yang salah, buka lagi slide yang terkait, lalu ulangi latihannya.";''')
h = rep(h, '''<button class="btn" type="button" id="rAgain">Ulangi</button></div></div>';''',
        '''' + (p.sekali ? "" : '<button class="btn" type="button" id="rAgain">Ulangi</button>') + '</div></div>';''')
h = rep(h, '$("rAgain").onclick = function () { openPaket(p.id); };\n  $("mainBtn").textContent = "Ulangi";',
        'if ($("rAgain")) $("rAgain").onclick = function () { openPaket(p.id); };\n  $("mainBtn").textContent = p.sekali ? "Selesai" : "Ulangi";')

# Routing: satu folder, cek sekali dijaga
h = rep(h, "function homeHash() { return FOLDER_HASH[Q ? folderOf(Q.p) : FOLDER] || \"\"; }", "function homeHash() { return \"\"; }")
h = rep(h, 'if (h.indexOf("#p/") === 0) { var id = decodeURIComponent(h.slice(3)); if (!Q || Q.p.id !== id || Q.submitted) openPaket(id); else show("quiz"); }',
        'if (h.indexOf("#p/") === 0) { var id = decodeURIComponent(h.slice(3)), pp = BYID[id]; if (pp && pp.jenis === "cek" && (!Q || Q.p.id !== id) && (pp.terkunci || cekSelesai(pp))) { location.hash = ""; return; } if (!Q || Q.p.id !== id) openPaket(id); else if (Q.submitted && !pp.sekali) openPaket(id); else show("quiz"); }')
h = rep(h, 'else { Q = null; FOLDER = h === "#uas" ? "uas" : (h === "#k8" ? "k8" : "bab"); show("home");',
        'else { Q = null; FOLDER = "k8"; show("home");')
# tombol utama setelah cek selesai: kembali ke beranda, bukan ulangi
h = rep(h, '$("mainBtn").addEventListener("click", trySubmit);',
        '$("mainBtn").addEventListener("click", function () { if (Q && Q.submitted && Q.p.sekali) { location.hash = ""; return; } trySubmit(); });')
h = h.replace('<button class="back" type="button" id="qBack">← Daftar paket</button>', '<button class="back" type="button" id="qBack">← Daftar topik</button>')
open(os.path.join(repo, "smp.html"), "w", encoding="utf-8").write(h)
print("smp.html dibuat,", len(h), "byte")
