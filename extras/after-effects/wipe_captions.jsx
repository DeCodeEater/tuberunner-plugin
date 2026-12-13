/*
 * TubeRunner - After Effects 2023 Wipe Captions Generator
 *
 * Reads a captions.json produced by tools/captions/capcut_to_captions.py (or
 * matching the Remotion Props schema) and builds live, editable, Yandou-style
 * Ra Shorts caption layers inside After Effects 2023.
 *
 * Compatible with ExtendScript (ES3). Do not use const/let/arrows/template literals.
 */

(function () {
  // ---------------------------------------------------------------------------
  // Defaults calibrated in After Effects 2023 (2026-12-08, 1080x1080).
  // CapCut-style dark-grey glow (Intensity 80%, Range 90%), slimmed stroke,
  // smooth caption grow (100% -> 108%) and tracking spread (1.2 -> 4.2 px/char).
  var DEFAULT_STYLE = {
    fontFamily: "Futura Caption",
    fontWeight: 700,
    italic: true,
    fontSize: 31.3,
    strokeChokePx: 0.55,
    color: "#FFFFFF",
    shadowColor: "#3D3D3D",
    shadowX: 2,
    shadowY: 2,
    shadowBlur: 7,
    shadowOpacity: 0.85,
    rimBlur: 12,
    rimOpacity: 1.0,
    glowBlur: 46,
    glowOpacity: 1.55,
    capTopY: 626.5,
    linePitch: 36,
    centerX: 540,
    maxLineWidth: 790,
    trackStart: 1.2,
    trackEnd: 4.2,
    scaleGrow: 1.08,
    revealFraction: 0.72,
    revealSoftPx: 24,
    ghostAlpha: 0.5,
    ghostLead: 0.25,
    minHold: 0.12,
    eraseLine: 0.26,
    eraseLineDelay: 0.18,
    eraseSoftPx: 280
  };

  var FONT_CANDIDATES = [
    "Futura-BoldOblique",
    "Jost-ExtraBoldItalic",
    "Jost-BoldItalic",
    "Arial-BoldItalicMT",
    "Arial-BoldItalic",
    "Arial-BoldMT"
  ];

  // ---------------------------------------------------------------------------
  // ES3 helpers
  // ---------------------------------------------------------------------------
  function clamp(v, lo, hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
  }

  function trimStr(s) {
    return String(s).replace(/^\s+|\s+$/g, "");
  }

  function hexToRgb01(hex) {
    var h = String(hex || "#FFFFFF").replace("#", "");
    if (h.length === 3) {
      h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    }
    var n = parseInt(h, 16);
    if (isNaN(n)) return [1, 1, 1];
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }

  function mergeStyle(base, overrides) {
    var out = {};
    var k;
    for (k in base) {
      if (base.hasOwnProperty(k)) out[k] = base[k];
    }
    if (overrides) {
      for (k in overrides) {
        if (overrides.hasOwnProperty(k) && overrides[k] !== undefined && overrides[k] !== null) {
          out[k] = overrides[k];
        }
      }
    }
    return out;
  }

  function scaleStyle(s, scale) {
    if (Math.abs(scale - 1) < 0.0001) return s;
    var out = mergeStyle(s, null);
    var fields = [
      "fontSize", "strokeChokePx", "shadowX", "shadowY", "shadowBlur", "rimBlur", "glowBlur",
      "capTopY", "linePitch", "centerX", "maxLineWidth", "trackStart", "trackEnd",
      "revealSoftPx", "eraseSoftPx"
    ];
    for (var i = 0; i < fields.length; i++) {
      out[fields[i]] = out[fields[i]] * scale;
    }
    return out;
  }

  function readJsonFile(fileObj) {
    fileObj.encoding = "UTF-8";
    if (!fileObj.open("r")) {
      throw new Error("Could not open JSON file: " + fileObj.fsName);
    }
    var raw = fileObj.read();
    fileObj.close();
    raw = raw.replace(/^\uFEFF/, "");
    raw = trimStr(raw);
    if (!raw || (raw.charAt(0) !== "{" && raw.charAt(0) !== "[")) {
      throw new Error("File does not appear to be valid JSON: " + fileObj.fsName);
    }
    return (new Function("return (" + raw + ");"))();
  }

  function resolveMaxTime(captions, fallback) {
    var maxT = fallback || 0;
    for (var i = 0; i < captions.length; i++) {
      if (captions[i].end > maxT) maxT = captions[i].end;
    }
    return Math.max(1, maxT);
  }

  // ---------------------------------------------------------------------------
  // Font & metric calibration via temporary scratch Text layer
  // ---------------------------------------------------------------------------
  function resolveFontName(scratchLayer, wantedFamily) {
    var textProp = scratchLayer.property("ADBE Text Properties").property("ADBE Text Document");
    var candidates = [];
    if (wantedFamily && wantedFamily !== "Futura Caption") {
      candidates.push(wantedFamily);
    }
    for (var i = 0; i < FONT_CANDIDATES.length; i++) {
      candidates.push(FONT_CANDIDATES[i]);
    }
    for (var j = 0; j < candidates.length; j++) {
      var cand = candidates[j];
      try {
        var doc = textProp.value;
        doc.font = cand;
        textProp.setValue(doc);
        var actual = textProp.value.font;
        if (actual && actual.toLowerCase().indexOf(cand.split("-")[0].toLowerCase()) === 0) {
          return actual;
        }
      } catch (e) {
        // try next candidate
      }
    }
    return textProp.value.font;
  }

  function configureTextDoc(textProp, fontName, fontSize, colorRgb, textStr) {
    var doc = textProp.value;
    doc.resetCharStyle();
    doc.resetParagraphStyle();
    doc.font = fontName;
    doc.fontSize = fontSize;
    doc.applyFill = true;
    doc.applyStroke = false;
    doc.fillColor = colorRgb;
    doc.justification = ParagraphJustification.CENTER_JUSTIFY;
    doc.tracking = 0;
    doc.text = textStr;
    textProp.setValue(doc);
  }

  function measureRawWidth(scratchLayer, str) {
    if (!str || str.length === 0) return 0;
    var textProp = scratchLayer.property("ADBE Text Properties").property("ADBE Text Document");
    var doc = textProp.value;
    doc.text = str;
    textProp.setValue(doc);
    return scratchLayer.sourceRectAtTime(0, false).width;
  }

  function collectUniqueChars(captions) {
    var seen = {};
    var list = [];
    for (var i = 0; i < captions.length; i++) {
      var cap = captions[i];
      var src = cap.text || "";
      if (cap.words && cap.words.length > 0) {
        var parts = [];
        for (var wi = 0; wi < cap.words.length; wi++) parts.push(cap.words[wi].text);
        src = parts.join(" ");
      }
      for (var ci = 0; ci < src.length; ci++) {
        var ch = src.charAt(ci);
        var key = "c_" + ch;
        if (ch !== " " && !seen.hasOwnProperty(key)) {
          seen[key] = true;
          list.push(ch);
        }
      }
    }
    return list;
  }

  function calibrateFontMetrics(comp, style, captions) {
    var scratch = comp.layers.addText("H");
    scratch.name = "__RA_SCRATCH_METRICS";
    scratch.position.setValue([style.centerX, style.capTopY]);

    var resolvedFont = resolveFontName(scratch, style.fontFamily);
    var effectiveFontSize = style.fontSize;
    if (resolvedFont.toLowerCase().indexOf("jost") === 0 && style.fontSize === DEFAULT_STYLE.fontSize) {
      effectiveFontSize = 33.5 * (comp.width / 1080);
    }

    var textProp = scratch.property("ADBE Text Properties").property("ADBE Text Document");
    configureTextDoc(textProp, resolvedFont, effectiveFontSize, [1, 1, 1], "H");
    var hRect = scratch.sourceRectAtTime(0, false);
    var capTopFromBaseline = hRect.top;
    var wH = hRect.width;
    var wHH = measureRawWidth(scratch, "H H");
    var spaceAdv = Math.max(1, wHH - 2 * wH);

    // Build character-advance lookup table once (~30-45 unique glyphs)
    var charAdv = {};
    var uniqueChars = collectUniqueChars(captions);
    for (var i = 0; i < uniqueChars.length; i++) {
      var ch = uniqueChars[i];
      var w = measureRawWidth(scratch, "H" + ch + "H");
      charAdv["c_" + ch] = Math.max(1, w - 2 * wH);
    }
    var fallbackAdv = effectiveFontSize * 0.55;

    // Calibrate AE Text Animator Tracking Amount units -> pixels
    var sampleText = "HE GRABBED A MACHETE";
    var r0 = (function () {
      measureRawWidth(scratch, sampleText);
      return scratch.sourceRectAtTime(0, false);
    })();

    var animators = scratch.property("ADBE Text Properties").property("ADBE Text Animators");
    var anim = animators.addProperty("ADBE Text Animator");
    var animProps = anim.property("ADBE Text Animator Properties");
    var trackProp = animProps.addProperty("ADBE Text Tracking Amount");
    trackProp.setValue(100);
    var r100 = scratch.sourceRectAtTime(0, false);

    var gaps = sampleText.length - 1;
    var pxPerCharPerUnit = (r100.width - r0.width) / (gaps * 100);
    if (!pxPerCharPerUnit || pxPerCharPerUnit <= 0) {
      pxPerCharPerUnit = effectiveFontSize / 1000;
    }
    var driftPerUnit = ((r100.left + r100.width / 2) - (r0.left + r0.width / 2)) / 100;

    anim.remove();

    return {
      scratch: scratch,
      fontName: resolvedFont,
      fontSize: effectiveFontSize,
      capTopFromBaseline: capTopFromBaseline,
      hHeight: hRect.height,
      pxPerCharPerUnit: pxPerCharPerUnit,
      driftPerUnit: driftPerUnit,
      charAdv: charAdv,
      spaceAdv: spaceAdv,
      fallbackAdv: fallbackAdv
    };
  }

  function fastTextWidth(metrics, str) {
    if (!str || str.length === 0) return 0;
    var sum = 0;
    for (var i = 0; i < str.length; i++) {
      var ch = str.charAt(i);
      if (ch === " ") {
        sum += metrics.spaceAdv;
      } else {
        var key = "c_" + ch;
        sum += metrics.charAdv.hasOwnProperty(key) ? metrics.charAdv[key] : metrics.fallbackAdv;
      }
    }
    return sum;
  }

  // ---------------------------------------------------------------------------
  // Line breaking & layout (ported from tools/captions/src/layout.ts)
  // ---------------------------------------------------------------------------
  function lineWidth(line, trackPx) {
    return line.glyphWidth + trackPx * Math.max(0, line.chars - 1);
  }

  function makeFastLine(words, metrics) {
    var parts = [];
    for (var i = 0; i < words.length; i++) parts.push(words[i].text);
    var text = parts.join(" ");
    return {
      text: text,
      wordsInput: words,
      glyphWidth: fastTextWidth(metrics, text),
      chars: text.length
    };
  }

  function finalizeLine(fastLine, metrics) {
    var words = fastLine.wordsInput;
    var text = fastLine.text;
    var estW = fastLine.glyphWidth;
    // Measure exact rendered width of the winning line once
    var actualW = measureRawWidth(metrics.scratch, text);
    var ratio = estW > 0 && actualW > 0 ? actualW / estW : 1.0;

    var out = [];
    var chars = 0;
    for (var j = 0; j < words.length; j++) {
      var w = words[j];
      var before = text.slice(0, chars);
      var x0 = chars > 0 ? fastTextWidth(metrics, before) * ratio : 0;
      var x1 = fastTextWidth(metrics, text.slice(0, chars + w.text.length)) * ratio;
      out.push({
        text: w.text,
        start: w.start,
        end: w.end,
        glyphX0: x0,
        glyphX1: x1,
        chars0: chars,
        chars1: chars + w.text.length
      });
      chars += w.text.length + 1;
    }

    return {
      text: text,
      glyphWidth: actualW > 0 ? actualW : estW,
      chars: text.length,
      words: out
    };
  }

  function layoutCaption(cap, style, metrics) {
    var words = cap.words || [];
    if (words.length === 0 && cap.text) {
      var tokens = trimStr(cap.text).split(/\s+/);
      var dt = (cap.end - cap.start) / Math.max(1, tokens.length);
      for (var tIdx = 0; tIdx < tokens.length; tIdx++) {
        words.push({
          text: tokens[tIdx],
          start: cap.start + tIdx * dt,
          end: cap.start + (tIdx + 1) * dt
        });
      }
    }

    var chosen;
    var one = makeFastLine(words, metrics);
    if (lineWidth(one, style.trackEnd) <= style.maxLineWidth || words.length < 2) {
      chosen = [one];
    } else {
      var best = null;
      var bestScore = Infinity;
      for (var k = 1; k < words.length; k++) {
        var a = makeFastLine(words.slice(0, k), metrics);
        var b = makeFastLine(words.slice(k), metrics);
        var wa = lineWidth(a, style.trackEnd);
        var wb = lineWidth(b, style.trackEnd);
        if (Math.max(wa, wb) > style.maxLineWidth) continue;
        var score = (wa <= wb ? 0 : 10000) + Math.abs(wb - wa);
        if (score < bestScore) {
          bestScore = score;
          best = [a, b];
        }
      }
      if (best) {
        chosen = best;
      } else {
        chosen = [];
        var cur = [];
        for (var i = 0; i < words.length; i++) {
          var trialWords = cur.concat([words[i]]);
          var trial = makeFastLine(trialWords, metrics);
          if (cur.length > 0 && lineWidth(trial, style.trackEnd) > style.maxLineWidth) {
            chosen.push(makeFastLine(cur, metrics));
            cur = [words[i]];
          } else {
            cur.push(words[i]);
          }
        }
        if (cur.length > 0) chosen.push(makeFastLine(cur, metrics));
      }
    }

    var finalized = [];
    for (var fi = 0; fi < chosen.length; fi++) {
      finalized.push(finalizeLine(chosen[fi], metrics));
    }
    return finalized;
  }

  // ---------------------------------------------------------------------------
  // Reveal curve math (ported from tools/captions/src/WipeCaptions.tsx)
  // ---------------------------------------------------------------------------
  function frontAt(knots, t, v) {
    var first = knots[0];
    var last = knots[knots.length - 1];
    if (t <= first[0]) return first[1] - v * (first[0] - t);
    for (var k = 1; k < knots.length; k++) {
      var t1 = knots[k][0];
      var x1 = knots[k][1];
      if (t <= t1) {
        var t0 = knots[k - 1][0];
        var x0 = knots[k - 1][1];
        return t1 <= t0 ? x1 : x0 + ((x1 - x0) * (t - t0)) / (t1 - t0);
      }
    }
    return last[1] + v * (t - last[0]);
  }

  function buildLineKnots(line, trackFn, mapFn, soft) {
    var knots = [];
    var px = -Infinity;
    var pt = -Infinity;
    function push(t, x) {
      if (t > pt) pt = t;
      if (x > px) px = x;
      knots.push([pt, px]);
    }
    for (var i = 0; i < line.words.length; i++) {
      var w = line.words[i];
      var tm0 = mapFn(w.start);
      var tm1 = mapFn(w.end);
      push(tm0, w.glyphX0 + trackFn(tm0) * w.chars0);
      push(tm1, w.glyphX1 + trackFn(tm1) * Math.max(0, w.chars1 - 1) + soft / 2);
    }
    var dt = knots[knots.length - 1][0] - knots[0][0];
    var dx = knots[knots.length - 1][1] - knots[0][1];
    var v = dt > 0.05 && dx > 0 ? dx / dt : 1500;
    return { knots: knots, v: v };
  }

  // ---------------------------------------------------------------------------
  // Prototype builders (built once, duplicated per line for fast AE DOM execution)
  // ---------------------------------------------------------------------------
  function addShadowEffect(layer, name, colorRgb, opacityVal, dirDeg, distPx, softPx) {
    var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Drop Shadow");
    fx.name = name;
    var colorProp = fx.property("ADBE Drop Shadow-0001");
    var opProp = fx.property("ADBE Drop Shadow-0002");
    var dirProp = fx.property("ADBE Drop Shadow-0003");
    var distProp = fx.property("ADBE Drop Shadow-0004");
    var softProp = fx.property("ADBE Drop Shadow-0005");

    colorProp.setValue([colorRgb[0], colorRgb[1], colorRgb[2], 1]);
    var maxOp = opProp.maxValue || 255;
    opProp.setValue(clamp(opacityVal, 0, 1) * maxOp);
    dirProp.setValue(dirDeg);
    distProp.setValue(distPx);
    softProp.setValue(softPx);
    return fx;
  }

  function applyThreeLayerShadow(layer, style) {
    if (style.strokeChokePx > 0) {
      var chFx = layer.property("ADBE Effect Parade").addProperty("ADBE Simple Choker");
      chFx.name = "RA Stroke Slim";
      chFx.property(2).setValue(style.strokeChokePx);
    }

    var col = hexToRgb01(style.shadowColor);
    // CapCut-style grey glow stack (Core -> Drop -> Wide Range).
    // Opacity > 1 stacks full 100% passes plus the remainder pass for denser wide halos.
    function addStackedShadow(baseName, opacity, dir, dist, soft) {
      if (opacity <= 0) return;
      var full = Math.floor(opacity);
      var rem = opacity - full;
      var idx = 1;
      for (var i = 0; i < full; i++) {
        var label = full === 1 && rem <= 0.01 ? baseName : baseName + " " + idx;
        addShadowEffect(layer, label, col, 1.0, dir, dist, soft);
        idx++;
      }
      if (rem > 0.01) {
        var remLabel = full === 0 ? baseName : baseName + " " + idx;
        addShadowEffect(layer, remLabel, col, rem, dir, dist, soft);
      }
    }

    addStackedShadow("RA Glow Core", style.rimOpacity, 135, 0, style.rimBlur);
    if (style.shadowOpacity > 0) {
      var dist = Math.sqrt(style.shadowX * style.shadowX + style.shadowY * style.shadowY);
      var dir = 90 + Math.atan2(style.shadowY, style.shadowX) * (180 / Math.PI);
      addStackedShadow("RA Drop", style.shadowOpacity, dir, dist, style.shadowBlur);
    }
    addStackedShadow("RA Glow Range", style.glowOpacity, 135, 0, style.glowBlur);
  }

  function addLinearWipe(layer, name, angleDeg, featherPx) {
    var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Linear Wipe");
    fx.name = name;
    fx.property("ADBE Linear Wipe-0002").setValue(angleDeg);
    fx.property("ADBE Linear Wipe-0003").setValue(featherPx);
    return fx;
  }

  function createPrototypeLayer(comp, name, duration, style, metrics, isGhost) {
    var layer = comp.layers.addText("H");
    layer.name = name;
    layer.inPoint = 0;
    layer.outPoint = duration;
    layer.position.setValue([style.centerX, style.capTopY]);

    var textProp = layer.property("ADBE Text Properties").property("ADBE Text Document");
    configureTextDoc(textProp, metrics.fontName, metrics.fontSize, hexToRgb01(style.color), "H");

    var animators = layer.property("ADBE Text Properties").property("ADBE Text Animators");
    var anim = animators.addProperty("ADBE Text Animator");
    anim.name = "RA Tracking";
    anim.property("ADBE Text Animator Properties").addProperty("ADBE Text Tracking Amount");

    applyThreeLayerShadow(layer, style);

    if (isGhost) {
      layer.property("ADBE Transform Group").property("ADBE Opacity").setValue(style.ghostAlpha * 100);
      addLinearWipe(layer, "RA Ghost Trim Behind", 90, style.revealSoftPx);
      addLinearWipe(layer, "RA Ghost Lead", -90, style.revealSoftPx);
      addLinearWipe(layer, "RA Erase", 90, style.eraseSoftPx);
    } else {
      addLinearWipe(layer, "RA Reveal", -90, style.revealSoftPx);
      addLinearWipe(layer, "RA Erase", 90, style.eraseSoftPx);
    }
    return layer;
  }

  // ---------------------------------------------------------------------------
  // Per-line instantiation + batch keyframing (setValuesAtTimes)
  // ---------------------------------------------------------------------------
  function populateLineLayers(mainLayer, ghostLayer, compWidth, compFps, cap, lines, lineIdx, posY, style, metrics) {
    var line = lines[lineIdx];
    var n = lines.length;
    var T0 = cap.start;
    var T1 = Math.max(T0 + 0.001, cap.end);
    var dtDur = T1 - T0;

    // Set text, position, and smooth whole-caption scale grow (keeping 2-line pitch proportional)
    var scaleGrow = style.scaleGrow || 1.0;
    var midLineIdx = (n - 1) * 0.5;
    var dyGrow = (lineIdx - midLineIdx) * style.linePitch * (scaleGrow - 1.0);
    if (Math.abs(scaleGrow - 1.0) > 0.0001) {
      var growTimes = [T0, T1];
      var posVals = [
        [style.centerX, posY],
        [style.centerX, posY + dyGrow]
      ];
      var scaleVals = [
        [100, 100],
        [100 * scaleGrow, 100 * scaleGrow]
      ];
      mainLayer.position.setValuesAtTimes(growTimes, posVals);
      mainLayer.scale.setValuesAtTimes(growTimes, scaleVals);
      ghostLayer.position.setValuesAtTimes(growTimes, posVals);
      ghostLayer.scale.setValuesAtTimes(growTimes, scaleVals);
    } else {
      mainLayer.position.setValue([style.centerX, posY]);
      ghostLayer.position.setValue([style.centerX, posY]);
    }

    var mainTextProp = mainLayer.property("ADBE Text Properties").property("ADBE Text Document");
    var mainDoc = mainTextProp.value;
    mainDoc.text = line.text;
    mainTextProp.setValue(mainDoc);

    ghostLayer.property("ADBE Text Properties").property("ADBE Text Document").expression =
      "thisComp.layer(index - 1).text.sourceText;";

    // Tracking keyframes (batch)
    var trackUnits0 = style.trackStart / metrics.pxPerCharPerUnit;
    var trackUnits1 = style.trackEnd / metrics.pxPerCharPerUnit;
    var trackTimes = [T0, T1];
    var trackVals = [trackUnits0, trackUnits1];

    mainLayer
      .property("ADBE Text Properties")
      .property("ADBE Text Animators")
      .property("RA Tracking")
      .property("ADBE Text Animator Properties")
      .property("ADBE Text Tracking Amount")
      .setValuesAtTimes(trackTimes, trackVals);

    ghostLayer
      .property("ADBE Text Properties")
      .property("ADBE Text Animators")
      .property("RA Tracking")
      .property("ADBE Text Animator Properties")
      .property("ADBE Text Tracking Amount")
      .setValuesAtTimes(trackTimes, trackVals);

    if (Math.abs(metrics.driftPerUnit) > 0.0001) {
      var apVals = [
        [metrics.driftPerUnit * trackUnits0, 0],
        [metrics.driftPerUnit * trackUnits1, 0]
      ];
      mainLayer.property("ADBE Transform Group").property("ADBE Anchor Point").setValuesAtTimes(trackTimes, apVals);
      ghostLayer.property("ADBE Transform Group").property("ADBE Anchor Point").setValuesAtTimes(trackTimes, apVals);
    }

    function trackAt(t) {
      var p = clamp((t - T0) / dtDur, 0, 1);
      return style.trackStart + (style.trackEnd - style.trackStart) * p;
    }

    var eraseTotal = style.eraseLine + (n - 1) * style.eraseLineDelay;
    var lastEnd = T0;
    if (cap.words && cap.words.length > 0) {
      for (var wi = 0; wi < cap.words.length; wi++) {
        if (cap.words[wi].end > lastEnd) lastEnd = cap.words[wi].end;
      }
    } else {
      lastEnd = T1 - eraseTotal - style.minHold;
    }
    var L = Math.max(0.001, lastEnd - T0);
    var avail = T1 - eraseTotal - style.minHold - T0;
    var kEnd = clamp(Math.min(style.revealFraction, avail / L), 0.5, 1);
    var cCoeff = 1 - kEnd;

    function mapTime(tw) {
      var d = clamp(tw - T0, 0, L);
      return T0 + d * (1 - (cCoeff * d) / L) + Math.max(0, tw - lastEnd);
    }

    var knotData = buildLineKnots(line, trackAt, mapTime, style.revealSoftPx);
    var knots = knotData.knots;
    var v = knotData.v;
    var lastKnotT = knots[knots.length - 1][0];

    function frontPx(tt) {
      var f = frontAt(knots, tt, v);
      if (tt > lastKnotT) {
        var wNow = lineWidth(line, trackAt(tt));
        return Math.max(f, wNow + style.revealSoftPx);
      }
      return f;
    }

    function scaleAt(t) {
      var p = clamp((t - T0) / dtDur, 0, 1);
      return 1.0 + (scaleGrow - 1.0) * p;
    }

    function compXFromLinePx(pxVal, tt) {
      var sc = scaleAt(tt);
      var wNow = lineWidth(line, trackAt(tt)) * sc;
      var leftEdge = style.centerX - wNow / 2;
      return leftEdge + pxVal * sc;
    }

    function wipePctMinus90(xMid, feather) {
      return clamp((100 * (compWidth + feather * 0.5 - xMid)) / (compWidth + feather), 0, 100);
    }

    function wipePctPlus90(xMid, feather) {
      return clamp((100 * (xMid + feather * 0.5)) / (compWidth + feather), 0, 100);
    }

    // Sample reveal every 2 frames across [T0, revealEnd] for fast batch keyframing
    var revealEnd = Math.min(T1, Math.max(lastKnotT + 0.08, T0 + 0.1));
    var step = 2 / compFps;
    var maxSampleT = Math.min(T1, T0 + L + 0.5);

    var revTimes = [];
    var mainPcts = [];
    var trimPcts = [];
    var leadPcts = [];
    var leadFeathers = [];

    for (var ts = T0; ts <= maxSampleT + step * 0.25; ts += step) {
      var t = Math.min(ts, T1);
      if (revTimes.length > 0 && t <= revTimes[revTimes.length - 1] + 0.0001) {
        if (t >= T1) break;
        continue;
      }
      var h = frontPx(t);
      var xSolid = compXFromLinePx(h, t);
      var xLead = compXFromLinePx(frontPx(t + style.ghostLead), t);
      if (xLead < xSolid + 1) xLead = xSolid + 1;

      var leadFeather = Math.max(style.revealSoftPx, xLead - xSolid);
      var xLeadMid = (xSolid + xLead) * 0.5;

      revTimes.push(t);
      mainPcts.push(wipePctMinus90(xSolid, style.revealSoftPx));
      trimPcts.push(wipePctPlus90(xSolid, style.revealSoftPx));
      leadPcts.push(wipePctMinus90(xLeadMid, leadFeather));
      leadFeathers.push(leadFeather);

      var lineRight = style.centerX + (lineWidth(line, trackAt(t)) * scaleAt(t)) / 2 + style.revealSoftPx + 10;
      if (t >= revealEnd && xSolid >= lineRight) break;
    }

    if (revTimes.length === 0) {
      revTimes.push(T0);
      mainPcts.push(0);
      trimPcts.push(100);
      leadPcts.push(0);
      leadFeathers.push(style.revealSoftPx);
    }

    var leadTimes = revTimes.slice(0);
    var lastSampleT = revTimes[revTimes.length - 1];
    if (lastSampleT < T1 - 0.0005) {
      revTimes.push(Math.min(T1, lastSampleT + step));
      mainPcts.push(0);
      trimPcts.push(100);
    }

    mainLayer.property("ADBE Effect Parade").property("RA Reveal").property("ADBE Linear Wipe-0001").setValuesAtTimes(revTimes, mainPcts);
    ghostLayer.property("ADBE Effect Parade").property("RA Ghost Trim Behind").property("ADBE Linear Wipe-0001").setValuesAtTimes(revTimes, trimPcts);
    var ghostLeadFx = ghostLayer.property("ADBE Effect Parade").property("RA Ghost Lead");
    ghostLeadFx.property("ADBE Linear Wipe-0001").setValuesAtTimes(leadTimes, leadPcts);
    ghostLeadFx.property("ADBE Linear Wipe-0003").setValuesAtTimes(leadTimes, leadFeathers);

    // Erase: left-to-right soft wipe out at the end of the caption
    var eEnd = T1 - (n - 1 - lineIdx) * style.eraseLineDelay;
    var eStart = eEnd - style.eraseLine;
    if (eEnd <= eStart + 0.0005) eEnd = eStart + 0.0005;

    var padX = Math.max(18 * (compWidth / 1080), Math.ceil(style.glowBlur * 1.25) + 6);
    var eraseMid0 = (style.centerX - (lineWidth(line, trackAt(eStart)) * scaleAt(eStart)) / 2) - style.eraseSoftPx * 0.5;
    var eraseMid1 = (style.centerX + (lineWidth(line, trackAt(eEnd)) * scaleAt(eEnd)) / 2) + padX + style.eraseSoftPx * 0.5;
    var eraseTimes = [eStart, eEnd];
    var eraseVals = [wipePctPlus90(eraseMid0, style.eraseSoftPx), wipePctPlus90(eraseMid1, style.eraseSoftPx)];

    mainLayer.property("ADBE Effect Parade").property("RA Erase").property("ADBE Linear Wipe-0001").setValuesAtTimes(eraseTimes, eraseVals);
    ghostLayer.property("ADBE Effect Parade").property("RA Erase").property("ADBE Linear Wipe-0001").setValuesAtTimes(eraseTimes, eraseVals);

    // Trim layer bounds and hide/lock shy ghost layer last
    mainLayer.inPoint = T0;
    mainLayer.outPoint = T1;
    ghostLayer.inPoint = T0;
    ghostLayer.outPoint = T1;
    ghostLayer.shy = true;
    ghostLayer.locked = true;
  }

  // ---------------------------------------------------------------------------
  // Main entry point
  // ---------------------------------------------------------------------------
  function main() {
    var autoCfg = $.global.__RA_CAPTIONS_AUTO_CONFIG || null;

    var captionsFile;
    if (autoCfg && autoCfg.captionsPath) {
      captionsFile = new File(autoCfg.captionsPath);
    } else {
      captionsFile = File.openDialog("Select captions.json", "JSON:*.json");
      if (!captionsFile) return;
    }

    var props = readJsonFile(captionsFile);
    var captions = props.captions || [];
    if (captions.length === 0) {
      throw new Error("No captions found in " + captionsFile.fsName);
    }

    if (!app.project) app.newProject();
    app.beginUndoGroup("RA Wipe Captions");

    try {
      var activeComp = app.project.activeItem;
      if (!(activeComp instanceof CompItem)) activeComp = null;

      var targetWidth = props.width || 1080;
      var targetHeight = props.height || 1080;
      var targetFps = props.fps || 30;
      var targetDuration = Math.max(props.duration || 0, resolveMaxTime(captions, 10) + 1.0);

      var videoItem = null;
      var masterComp = null;

      if (autoCfg) {
        if (autoCfg.videoPath) {
          var vf = new File(autoCfg.videoPath);
          if (vf.exists) {
            videoItem = app.project.importFile(new ImportOptions(vf));
          }
        }
      } else if (activeComp) {
        masterComp = activeComp;
        targetWidth = activeComp.width;
        targetHeight = activeComp.height;
        targetFps = activeComp.frameRate;
        targetDuration = Math.max(activeComp.duration, targetDuration);
      } else {
        var videoFile = File.openDialog(
          "Optional: Select exported CapCut video (.mp4/.mov), or Cancel for captions-only comp",
          "Video:*.mp4;*.mov;*.mkv;All Files:*.*"
        );
        if (videoFile) {
          videoItem = app.project.importFile(new ImportOptions(videoFile));
        }
      }

      if (videoItem && !masterComp) {
        targetWidth = videoItem.width || targetWidth;
        targetHeight = videoItem.height || targetHeight;
        targetFps = videoItem.frameRate || targetFps;
        targetDuration = Math.max(videoItem.duration || 0, targetDuration);
        masterComp = app.project.items.addComp(
          "RA Short Final",
          targetWidth,
          targetHeight,
          1.0,
          targetDuration,
          targetFps
        );
        masterComp.layers.add(videoItem);
      }

      var captionsComp = app.project.items.addComp(
        "RA Captions",
        targetWidth,
        targetHeight,
        1.0,
        targetDuration,
        targetFps
      );
      captionsComp.hideShyLayers = true;

      var bgSolid = null;
      if (autoCfg && autoCfg.bgColor && autoCfg.bgColor.length === 3) {
        bgSolid = captionsComp.layers.addSolid(
          autoCfg.bgColor,
          "RA Calibration BG",
          targetWidth,
          targetHeight,
          1.0,
          targetDuration
        );
      }

      var style = scaleStyle(mergeStyle(DEFAULT_STYLE, props.style), targetWidth / 1080);
      var metrics = calibrateFontMetrics(captionsComp, style, captions);

      // Build 1 Main prototype + 1 Ghost prototype, then duplicate per caption line
      var protoMain = createPrototypeLayer(captionsComp, "__RA_PROTO_MAIN", targetDuration, style, metrics, false);
      var protoGhost = createPrototypeLayer(captionsComp, "__RA_PROTO_GHOST", targetDuration, style, metrics, true);

      var totalLines = 0;
      for (var ci = 0; ci < captions.length; ci++) {
        var cap = captions[ci];
        var lines = layoutCaption(cap, style, metrics);
        for (var li = 0; li < lines.length; li++) {
          totalLines++;
          var line = lines[li];
          var posY = style.capTopY + li * style.linePitch - metrics.capTopFromBaseline;
          var tag = "C" + (ci + 1) + (lines.length > 1 ? "_L" + (li + 1) : "") + " " + line.text.slice(0, 22);

          var mainLayer = protoMain.duplicate();
          mainLayer.moveToEnd();
          mainLayer.name = tag;

          var ghostLayer = protoGhost.duplicate();
          ghostLayer.moveToEnd();
          ghostLayer.name = "[Ghost] " + tag;

          populateLineLayers(mainLayer, ghostLayer, targetWidth, targetFps, cap, lines, li, posY, style, metrics);
        }
      }

      protoMain.remove();
      protoGhost.remove();
      metrics.scratch.remove();
      if (bgSolid) {
        bgSolid.moveToEnd();
        bgSolid.locked = true;
      }

      captionsComp.comment =
        "captions=" + captions.length +
        "; lines=" + totalLines +
        "; font=" + metrics.fontName +
        "; fontSize=" + metrics.fontSize.toFixed(2) +
        "; hHeight=" + metrics.hHeight.toFixed(2) +
        "; capTopFromBaseline=" + metrics.capTopFromBaseline.toFixed(2) +
        "; pxPerCharPerUnit=" + metrics.pxPerCharPerUnit.toFixed(5) +
        "; driftPerUnit=" + metrics.driftPerUnit.toFixed(5);

      if (masterComp) {
        var overlayLayer = masterComp.layers.add(captionsComp);
        overlayLayer.startTime = 0;
        overlayLayer.moveToBeginning();
        masterComp.openInViewer();
      } else {
        captionsComp.openInViewer();
      }

      if (autoCfg && autoCfg.outAepPath) {
        app.project.save(new File(autoCfg.outAepPath));
      }

      if (!autoCfg) {
        alert(
          "RA Wipe Captions created.\n" +
            "Captions: " + captions.length + "\n" +
            "Lines: " + totalLines + "\n" +
            "Font: " + metrics.fontName + "\n" +
            "Comp: " + (masterComp ? masterComp.name + " (with RA Captions)" : captionsComp.name)
        );
      }
    } finally {
      app.endUndoGroup();
    }
  }

  main();
})();
