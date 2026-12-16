// rm-cut 10.5-33.5 s. Arc: rune(3 beats) -> swarm(3) -> DART climax(9, -1000 on beat 34) -> symbols(2) -> voxel(3)
// -> 2027 rule diagrams(13) -> cloud(4) -> slogan(4) -> lockup hold(5). Flashes only on -1000, HEAVY, lock.

S.seqShot = function (comp, item, name, c0, c1) {
    var ly = comp.layers.add(item);
    ly.name = name; ly.startTime = S.fr(c0);
    L.pos(ly).setValue([960, 540]);
    S.win(ly, c0, c1);
    return ly;
};
S.big = function (comp, txt, pos, size, color, f0, f1, name, just) {
    var t = L.text(comp, "", { font: FONT_BOLD, size: size, color: color, just: just || "C", name: name, pos: pos });
    L.expr(L.srcText(t), S.decodeExpr(txt, f0));
    S.punch(t, f0 + 3 + Math.ceil(txt.length * 1.2), 112);
    S.win(t, f0, f1);
    return t;
};
S.circle = function (c, r, n) { var o = []; for (var i = 0; i < (n || 40); i++) { var a = i / (n || 40) * Math.PI * 2; o.push([c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r]); } return { pts: o, closed: true }; };
S.rect = function (x0, y0, x1, y1) { return { pts: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed: true }; };
S.fill = function (ly, color, opacity) {
    var root = ly.property("ADBE Root Vectors Group");
    root.addProperty("ADBE Vector Graphic - Fill").name = "fill";
    var fl = ly.property("ADBE Root Vectors Group").property("fill");
    fl.property("ADBE Vector Fill Color").setValue([color[0], color[1], color[2], 1]);
    fl.property("ADBE Vector Fill Opacity").setValue(opacity === undefined ? 100 : opacity);
    return fl;
};
S.label = function (comp, txt, pos, color, f0, f1, name, size, just) {
    var t = L.text(comp, "", { font: FONT_SEMI, size: size || CFG.T.cap, color: color, tracking: 100, name: name, pos: pos, just: just });
    L.expr(L.srcText(t), S.typeExpr(txt, f0, 4));
    S.win(t, f0, f1);
    return t;
};

// 252-288 rune (dandelion dot-matrix): hero lit, background texture under a third
S.rune = function (comp) {
    var c0 = CFG.cut.rune, c1 = CFG.cut.swarm, col = CFG.col;
    S.seqShot(comp, ASSETS.rune, "RUNE_seq", c0, c1);
    var st = L.text(comp, "", { font: FONT_SEMI, size: CFG.T.ui, color: col.white, just: "C", tracking: 60, name: "RUNE_state", pos: [960, 575] });
    L.expr(L.srcText(st), L.F + "var t=f-" + c0 + ";var n=t<12?0:Math.min(5,1+Math.floor((t-12)/6));t<4?'':(n<5?n+'/5':'ACTIVATED')");
    S.win(st, c0, c1);
    var bg = L.shape(comp, "rect", [250, 60], [0, 0, 0], [960, 562], "RUNE_plate");
    bg.moveAfter(st); S.win(bg, c0 + 4, c1);
    S.big(comp, "ENERGY RUNE", [CFG.GX, 170], CFG.T.sub, col.lime, c0 + 2, c1, "RUNE_big", "L");
    S.detail(comp, "5 arms · small 1/3π rad/s · large spd=a·sin(ωt)+b · a∈[0.780,1.045] ω∈[1.884,2.000] b=2.090-a", null, c0 + 10, c1);
};

// 288-324 projectile swarm on the outpost
S.swarm = function (comp) {
    // radar crack: the 井 antenna radiates the information wave, jammers are filtered away, enemy intel decodes
    var c0 = CFG.cut.swarm, c1 = CFG.cut.dart, col = CFG.col;
    S.seqShot(comp, ASSETS.radar, "RADAR_seq", c0, c1);
    var t1 = L.text(comp, "", { font: FONT_CJK, size: CFG.T.sub, color: col.white, name: "RADAR_cn", pos: [CFG.GX, 190] });
    L.expr(L.srcText(t1), S.decodeExpr("雷达 · 破解信息波", c0 + 2));
    S.punch(t1, c0 + 6, 110);
    var t2 = L.text(comp, "", { font: FONT_SEMI, size: CFG.T.ui, color: col.lime, name: "RADAR_en", pos: [CFG.GX, 250] });
    L.expr(L.srcText(t2), S.typeExpr("> demod 2-GFSK @ 433.2 MHz", c0 + 6, 3));
    var t3 = L.text(comp, "", { font: FONT_CJK, size: CFG.T.ui, color: col.lime, name: "RADAR_ok", pos: [1450, 720] });
    L.expr(L.srcText(t3), S.decodeExpr("已破解", c0 + 74));
    S.punch(t3, c0 + 76, 112);
    var ls = [t1, t2, t3];
    for (var i = 0; i < ls.length; i++) S.win(ls[i], c0, c1);
    S.detail(comp, "雷达基座发射源：信息波载有对方信息，混入三级干扰波 · info wave + 3 jammer levels · 2-GFSK · 433.2 MHz", null, c0 + 10, c1);
};

// 324-432 DART, the climax. Black field, one base, one reticle, one arc. Speed ramp: flight 100% -> 25% just before
// contact, the slowest frame lands on beat 34 (f 408), snaps back; -1000 at 320 pt; then armor blooms, 6 plates light.
S.dart = function (comp) {
    var c0 = CFG.cut.dart, c1 = CFG.cut.symbols, col = CFG.col, HIT = CFG.cut.dartHit, H1 = CFG.cut.dartH1, H2 = CFG.cut.dartH2;
    var BX = 1440, BY = 560, BLUE = [0.11, 0.61, 0.99];
    // base in plan: plinth hex, 3 petals, 6 armor plates under them, dart module on top
    function hexPts(r, rot) { var o = []; for (var i = 0; i < 6; i++) { var a = (rot || 0) * Math.PI / 180 + i * Math.PI / 3; o.push([BX + Math.cos(a) * r, BY + Math.sin(a) * r]); } return { pts: o, closed: true }; }
    var plinth = S.path(comp, "DART_plinth", [hexPts(190)], [0.28, 0.30, 0.34], 2);
    S.draw(plinth, c0, c0 + 8); S.win(plinth, c0, c1);
    var plates = [];
    for (var k = 0; k < 6; k++) {
        var a = (k * 60 + 30) * Math.PI / 180, px = BX + Math.cos(a) * 118, py = BY + Math.sin(a) * 118, nx = -Math.sin(a), ny = Math.cos(a);
        plates.push({ pts: [[px + nx * 34 - Math.cos(a) * 10, py + ny * 34 - Math.sin(a) * 10], [px + nx * 34 + Math.cos(a) * 10, py + ny * 34 + Math.sin(a) * 10],
            [px - nx * 34 + Math.cos(a) * 10, py - ny * 34 + Math.sin(a) * 10], [px - nx * 34 - Math.cos(a) * 10, py - ny * 34 - Math.sin(a) * 10]], closed: true });
    }
    var pl = S.path(comp, "DART_plates", plates, BLUE, 2);
    S.fill(pl, BLUE, 0);
    // plates wake after the bloom: two-frame flicker, then breathe
    L.expr(pl.property("ADBE Root Vectors Group").property("fill").property("ADBE Vector Fill Opacity"), L.F + "var t=f-" + (HIT + 8) + ";t<0?0:(t<6&&t%2==1?15:70+15*Math.sin(t/4))");
    L.expr(L.xf(pl, "ADBE Opacity"), L.F + "f<" + (HIT + 6) + "?35:100");
    S.win(pl, c0, c1);
    for (var p = 0; p < 3; p++) {
        var th = (p * 120 + 90) * Math.PI / 180, cxp = BX + Math.cos(th) * 92, cyp = BY + Math.sin(th) * 92;
        var tx = -Math.sin(th), ty = Math.cos(th);
        var petal = S.path(comp, "DART_petal" + p, [{ pts: [[cxp + tx * 110 - Math.cos(th) * 55, cyp + ty * 110 - Math.sin(th) * 55], [cxp + tx * 150 + Math.cos(th) * 55, cyp + ty * 150 + Math.sin(th) * 55],
            [cxp - tx * 150 + Math.cos(th) * 55, cyp - ty * 150 + Math.sin(th) * 55], [cxp - tx * 110 - Math.cos(th) * 55, cyp - ty * 110 - Math.sin(th) * 55]], closed: true }], col.grey, 2.5);
        S.fill(petal, [0.10, 0.11, 0.13], 100);
        S.draw(petal, c0 + 2, c0 + 10);
        L.xf(petal, "ADBE Anchor Point").setValue([BX, BY]); L.pos(petal).setValue([BX, BY]);
        // bloom: slide out along the petal normal with overshoot, burn orange on contact, cool to dim grey
        L.expr(L.pos(petal), L.F + "var t=f-" + (HIT + 2) + ";var b=t<0?0:1-Math.exp(-t/3)*Math.cos(t*0.45);value+[" + (Math.cos(th) * 120).toFixed(2) + "," + (Math.sin(th) * 120).toFixed(2) + "]*b");
        L.expr(petal.property("ADBE Root Vectors Group").property("stroke").property("ADBE Vector Stroke Color"),
            L.F + "var t=f-" + HIT + ";t<0?value:(t<5?[1,0.78,0.14,1]:(t<18?linear(t,5,18,[1,0.78,0.14,1],[1,0.48,0.06,1]):linear(t,18,36,[1,0.48,0.06,1],[0.35,0.36,0.4,1])))");
        petal.moveBefore(pl);
        S.win(petal, c0, c1);
    }
    var core = L.shape(comp, "rect", [34, 34], col.lime, [BX, BY], "DART_module");
    L.expr(L.xf(core, "ADBE Opacity"), L.F + "(f>=" + HIT + "&&f<" + (HIT + 10) + "&&f%2==0)?0:100");
    S.win(core, c0 + 6, c1);
    // shield ring: 12 arcs, shatter outward on contact
    for (var s = 0; s < 12; s++) {
        var a0 = s * 30 + 4, a1 = s * 30 + 26, arc = [];
        for (var q = 0; q <= 6; q++) { var aa = (a0 + (a1 - a0) * q / 6) * Math.PI / 180; arc.push([BX + Math.cos(aa) * 250, BY + Math.sin(aa) * 250]); }
        var mid = (a0 + a1) / 2 * Math.PI / 180;
        var sh = S.path(comp, "DART_shield" + s, [{ pts: arc }], [0.62, 0.86, 1.0], 2);
        S.draw(sh, c0 + 4, c0 + 10);
        L.expr(L.pos(sh), L.F + "var t=f-" + HIT + ";var d=t<0?0:260*(1-Math.exp(-t/4));value+[" + Math.cos(mid).toFixed(4) + "*d," + Math.sin(mid).toFixed(4) + "*d]");
        L.expr(L.xf(sh, "ADBE Opacity"), L.F + "f<" + HIT + "?(55+15*Math.sin(f/5+" + s + ")):linear(f," + HIT + "," + (HIT + 12) + ",100,0)");
        S.win(sh, c0, c1);
    }
    // lock-on reticle
    var ret = S.path(comp, "DART_reticle", [{ pts: [[-60, -36], [-60, -60], [-36, -60]] }, { pts: [[36, -60], [60, -60], [60, -36]] },
        { pts: [[60, 36], [60, 60], [36, 60]] }, { pts: [[-36, 60], [-60, 60], [-60, 36]] }], col.lime, 3);
    L.pos(ret).setValue([BX, BY]);
    L.expr(L.xf(ret, "ADBE Scale"), L.F + "var t=f-" + (c0 + 4) + ";var k=t<0?0:ease(t,0,5,300,100);[k,k]");
    L.expr(L.xf(ret, "ADBE Rotate Z"), L.F + "ease(f," + (c0 + 4) + "," + (c0 + 9) + ",45,0)");
    L.expr(L.xf(ret, "ADBE Opacity"), L.F + "var t=f-" + (c0 + 4) + ";(t<0||f>=" + HIT + ")?0:(t<5&&t%2==1?30:100)");
    S.win(ret, c0, HIT);
    S.label(comp, "LOCK · TERMINAL-MOVING TARGET", [BX + 80, BY - 76], col.lime, c0 + 8, HIT, "DART_lock");
    // dart flight with a speed ramp: progress p(f) runs 100% then drops to 25% into contact; slowest frame on HIT
    var A = [CFG.GX + 40, 900], C = [660, 140], B = [BX, BY];
    var arc2 = [];
    for (var u = 0; u <= 40; u++) { var tt = u / 40; arc2.push([(1 - tt) * (1 - tt) * A[0] + 2 * (1 - tt) * tt * C[0] + tt * tt * B[0], (1 - tt) * (1 - tt) * A[1] + 2 * (1 - tt) * tt * C[1] + tt * tt * B[1]]); }
    var FL0 = HIT - 36, RAMP = HIT - 10;
    var P = "var p=f<" + FL0 + "?0:(f<" + RAMP + "?linear(f," + FL0 + "," + RAMP + ",0,0.86):(f<" + HIT + "?ease(f," + RAMP + "," + HIT + ",0.86,1):1));";
    var trail = S.path(comp, "DART_trail", [{ pts: arc2 }], col.lime, 3);
    L.expr(trail.property("ADBE Root Vectors Group").property("trim").property("ADBE Vector Trim End"), L.F + P + "p*100");
    L.expr(trail.property("ADBE Root Vectors Group").property("trim").property("ADBE Vector Trim Start"), L.F + P + "f<" + HIT + "?Math.max(0,p-0.35)*100:linear(f," + HIT + "," + (HIT + 8) + ",65,100)");
    S.win(trail, FL0, c1);
    var head = L.shape(comp, "ellipse", [16, 16], [1, 0.96, 0.78], [0, 0], "DART_head");
    L.expr(L.pos(head), L.F + P + "var A=" + L.ser(A) + ",C=" + L.ser(C) + ",B=" + L.ser(B) + ";var q=1-p;[q*q*A[0]+2*q*p*C[0]+p*p*B[0],q*q*A[1]+2*q*p*C[1]+p*p*B[1]]");
    L.expr(L.xf(head, "ADBE Opacity"), L.F + "(f<" + FL0 + "||f>=" + HIT + ")?0:100");
    S.win(head, FL0, HIT + 1);
    // contact: the one flash, shock rings, -1000 at hit size
    S.flash(comp, HIT, 85);
    for (var r = 0; r < 3; r++) {
        var ring = S.path(comp, "DART_ring" + r, [S.circle([0, 0], 40, 48)], [[1, 0.96, 0.78], [1, 0.78, 0.14], [1, 0.48, 0.06]][r], 3 - r * 0.5);
        L.pos(ring).setValue([BX, BY]);
        L.expr(L.xf(ring, "ADBE Scale"), L.F + "var t=f-" + (HIT + r * 2) + ";t<0?[0,0]:[100+(" + (700 + r * 400) + ")*(1-Math.exp(-t/6)),100+(" + (700 + r * 400) + ")*(1-Math.exp(-t/6))]");
        L.expr(L.xf(ring, "ADBE Opacity"), L.F + "var t=f-" + (HIT + r * 2) + ";t<0?0:linear(t,0,16,100,0)");
        ring.blendingMode = BlendingMode.ADD;
        S.win(ring, HIT, c1);
    }
    var dmg = L.text(comp, "-1000", { font: FONT_BOLD, size: CFG.T.hit, color: col.white, name: "DART_big", pos: [CFG.GX, 470] });
    S.punch(dmg, HIT, 120);
    L.expr(L.xf(dmg, "ADBE Opacity"), L.F + "f<" + HIT + "?0:100");
    S.win(dmg, HIT, c1);
    var open_ = L.text(comp, "", { font: FONT_BOLD, size: CFG.T.sub, color: [1, 0.78, 0.14], name: "DART_open", pos: [CFG.GX, 600] });
    L.expr(L.srcText(open_), S.decodeExpr("ARMOR OPEN", HIT + 6));
    S.win(open_, HIT, c1);
    var hp = L.text(comp, "", { font: FONT_SEMI, size: CFG.T.ui, color: col.grey, name: "DART_hp", pos: [CFG.GX, 670] });
    L.expr(L.srcText(hp), L.F + "f<" + (HIT + 10) + "?'':(f<" + H1 + "?'BASE 5000 → 4000 · SHIELD 150 → 0':(f<" + H2 + "?'BASE 4000 → 3800 · 42mm':'BASE 3800 → 3600 · 42mm'))");
    S.win(hp, HIT + 10, c1);
    // two 42 mm rounds from the red side into the exposed front plates (plates at 150 deg and 210 deg)
    var hits = [[H1, 150], [H2, 210]];
    for (var hI = 0; hI < 2; hI++) {
        var hf = hits[hI][0], ang = hits[hI][1] * Math.PI / 180;
        var tgt = [BX + Math.cos(ang) * 118, BY + Math.sin(ang) * 118], from = [-60, tgt[1] + (hI ? 60 : -60)];
        var ball = L.shape(comp, "ellipse", [44, 44], [1, 1, 1], [0, 0], "DART_42mm" + hI);
        L.expr(L.pos(ball), L.F + "var A=" + L.ser(from) + ",B=" + L.ser(tgt) + ";var u=clamp((f-" + (hf - 5) + ")/5,0,1);A+(B-A)*u");
        L.expr(L.xf(ball, "ADBE Opacity"), L.F + "(f<" + (hf - 5) + "||f>=" + hf + ")?0:100");
        S.win(ball, hf - 5, hf + 1);
        var tr = S.path(comp, "DART_42mm_trail" + hI, [{ pts: [from, tgt] }], [1, 1, 1], 4);
        L.expr(tr.property("ADBE Root Vectors Group").property("trim").property("ADBE Vector Trim End"), L.F + "clamp((f-" + (hf - 5) + ")/5,0,1)*100");
        L.expr(tr.property("ADBE Root Vectors Group").property("trim").property("ADBE Vector Trim Start"), L.F + "clamp((f-" + (hf - 3) + ")/5,0,1)*100");
        S.win(tr, hf - 5, hf + 3);
        var fl = L.shape(comp, "rect", [30, 76], [1, 1, 1], tgt, "DART_plateflash" + hI);
        L.xf(fl, "ADBE Rotate Z").setValue(hits[hI][1] + 90);
        L.expr(L.xf(fl, "ADBE Opacity"), L.F + "var t=f-" + hf + ";t<0?0:linear(t,0,5,100,0)");
        S.win(fl, hf, hf + 6);
        var pop = S.path(comp, "DART_pop" + hI, [S.circle([0, 0], 30, 32)], [1, 1, 1], 3);
        L.pos(pop).setValue(tgt);
        L.expr(L.xf(pop, "ADBE Scale"), L.F + "var t=f-" + hf + ";t<0?[0,0]:[100+t*60,100+t*60]");
        L.expr(L.xf(pop, "ADBE Opacity"), L.F + "var t=f-" + hf + ";t<0?0:linear(t,0,8,100,0)");
        pop.blendingMode = BlendingMode.ADD;
        S.win(pop, hf, hf + 9);
        var n = L.text(comp, "-200", { font: FONT_BOLD, size: CFG.T.sub, color: col.white, just: "C", name: "DART_200_" + hI, pos: [BX + 330, BY + (hI ? 80 : -60)] });
        S.punch(n, hf, 125);
        L.expr(L.pos(n), L.F + "var t=f-" + hf + ";value-[0,t<0?0:ease(t,0,14,0,40)]");
        L.expr(L.xf(n, "ADBE Opacity"), L.F + "var t=f-" + hf + ";t<0?0:(t<14?100:linear(t,14,20,100,0))");
        S.win(n, hf, c1);
        var sh2 = L.nul(comp, "DART_kick" + hI, [0, 0]); S.win(sh2, hf, hf + 1);
    }
    // name of the weapon, top-left: Chinese first, English under it
    var nm = L.text(comp, "", { font: FONT_CJK, size: CFG.T.sub, color: col.lime, name: "DART_name", pos: [CFG.GX, 170] });
    L.expr(L.srcText(nm), S.decodeExpr("破阵天矛", c0 + 1));
    S.punch(nm, c0 + 4, 110);
    S.win(nm, c0, c1);
    var nme = L.text(comp, "", { font: FONT_SEMI, size: CFG.T.cap, color: col.dim, name: "DART_name_en", pos: [CFG.GX, 214] });
    L.expr(L.srcText(nme), S.typeExpr("DART SYSTEM · TERMINAL GUIDANCE", c0 + 5, 5));
    S.win(nme, c0, c1);
    // world shake on contact
    var shake = L.nul(comp, "DART_shake", [0, 0]);
    S.win(shake, c0, c1);
    S.detail(comp, "dart target: terminal-moving 1000 · one hit opens the enemy base armor · 6 base armor modules exposed", null, c0 + 12, c1);
};

// 432-456 code-symbol surge (plain hard cut)
S.symbols = function (comp) {
    var c0 = CFG.cut.symbols, c1 = CFG.cut.voxel;
    S.seqShot(comp, ASSETS.symbols, "SYM_seq", c0, c1);
};

// 456-492 Blender voxel field
S.voxel = function (comp) {
    var c0 = CFG.cut.voxel, c1 = CFG.cut.diff, col = CFG.col;
    S.seqShot(comp, ASSETS.voxel, "VOX_clip", c0, c1);
    var t = L.text(comp, "", { font: FONT_SEMI, size: CFG.T.ui, color: col.green, name: "VOX_t", pos: [CFG.GX, 130] });
    L.expr(L.srcText(t), S.typeExpr("> render field --voxel 200mm", c0 + 2, 2.4));
    S.win(t, c0, c1);
    S.detail(comp, "rmuc2026_v1_2_0.obj · 11 923 voxels · 28 000 × 15 000 mm", null, c0 + 12, c1);
};

// 492-648 2027 rule changes as diagrams. Layout per panel: title top-left (sub size), diagram right, caption line at
// the detail baseline. Each panel is 2.5-3 beats; HEAVY merge closes it.
S.diff = function (comp) {
    S.diffMap(comp);
};

// 648-696 word field knocked out by RMUC -> 2027 (plain cuts; the swap is a glitch, not a flash)
S.cloud = function (comp) {
    // upper half: RM terms; lower half: teams + schools (RMUC 2026 regional list + 2025 award lists); hollow RMUC -> 2027
    var c0 = CFG.cut.cloud, c1 = CFG.cut.slogan;
    S.seqShot(comp, ASSETS.cloud2, "CLOUD_seq", c0, c1);
    S.detail(comp, "上：RM 术语 · 下：117 支参赛队伍与高校（RMUC 2026 区域赛名单 · 2025 获奖名单）", null, c0 + 6, c1);
};

// 696-744 slogan: 造个奇迹 is the headline (white, main size); the other two lines step down in value and size.
S.mixLine = function (comp, parts, x, y, size, f0, name) {
    var cx = x, lys = [];
    for (var i = 0; i < parts.length; i++) {
        var pr = parts[i], cjk = pr[2] === "cjk";
        var t = L.text(comp, pr[0], { font: cjk ? FONT_CJK : FONT_BOLD, size: size, color: pr[1], name: name + "_" + i, pos: [cx, y + (cjk ? size * 0.02 : 0)] });
        var w = t.sourceRectAtTime(0, false).width;
        var s0 = f0 + i * 3;
        L.expr(L.srcText(t), L.F + "var s='" + L.esc(pr[0]) + "',t=f-" + s0 + ";t<0?'':s.substr(0,Math.min(s.length,Math.floor(t*" + (cjk ? 1.1 : 2) + "+1)))");
        lys.push(t);
        cx += w + size * (cjk ? 0.04 : 0.02);
    }
    return lys;
};
S.slogan = function (comp) {
    // 七个月 / 七分钟 / 全是奇迹 / 不来试试？ — one line per beat, stepped right; the headline line is the biggest, white
    var c0 = CFG.cut.slogan, c1 = CFG.cut.lock, col = CFG.col, step = 150;
    var dimG = [col.green[0] * 0.8, col.green[1] * 0.8, col.green[2] * 0.8], dimW = [0.72, 0.74, 0.78];
    var all = [];
    all = all.concat(S.mixLine(comp, [["*//", dimG, "mono"], ["七个月", dimG, "cjk"]], CFG.GX + 160, 300, CFG.T.sub, c0 + 2, "SLG_1"));
    all = all.concat(S.mixLine(comp, [["七分钟", dimG, "cjk"]], CFG.GX + 160 + step, 440, CFG.T.sub, c0 + 14, "SLG_2"));
    var hl = S.mixLine(comp, [["全是奇迹", col.white, "cjk"]], CFG.GX + 160 + step * 2, 650, CFG.T.main, c0 + 26, "SLG_3");
    for (var h = 0; h < hl.length; h++) S.punch(hl[h], c0 + 32, 108);
    all = all.concat(hl);
    all = all.concat(S.mixLine(comp, [["{", dimW, "mono"], ["不来试试？", dimW, "cjk"], ["}>", dimW, "mono"]], CFG.GX + 160 + step * 3, 820, CFG.T.sub, c0 + 44, "SLG_4"));
    for (var i = 0; i < all.length; i++) S.win(all[i], c0, c1);
};

// 744-804 lockup: own text wordmark; block wipes with ease-out + 3% overshoot; long hold (resolve)
S.lock = function (comp) {
    // ending: team-name cloud with 機甲大師 hollowed out, banner slogans (成品横幅) cycling above; lands on the closing hit
    var c0 = CFG.cut.lock, c1 = CFG.cut.end;
    S.flash(comp, c0, 80);
    var sq = S.seqShot(comp, ASSETS.ending, "ENDING_seq", c0, c1);
    // resolve: a slow 3% push over the whole hold, fade to black on the last 14 frames (after the music has rung out)
    L.expr(L.xf(sq, "ADBE Scale"), L.F + "var k=100+3*Math.max(0,f-" + c0 + ")/" + (c1 - c0) + ";[k,k]");
    L.expr(L.xf(sq, "ADBE Opacity"), L.F + "ease(f," + (c1 - 14) + "," + (c1 - 1) + ",100,0)");
    S.detail(comp, "117 支 RMUC 参赛队伍 · 标语取自 RoboMaster 成品横幅", null, c0 + 12, c1);
};
