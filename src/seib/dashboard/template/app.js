/* SEIB — dashboard local (JavaScript puro, sem rede, sem biblioteca).
 *
 * Regras de exibição (docs/phase-2/12_MATRIX_AND_DASHBOARD_DATA.md §3 e SCORING_METHOD_V0.2 §1–2):
 *  - nota e posição só aparecem quando o motor as deu (publication_state = ranked);
 *  - pilar abaixo do limiar de cobertura aparece como INSUFICIENTE, sem número;
 *  - célula sem valor mostra a categoria de ausência; nunca zero, nunca vazio;
 *  - proxies só em bloco próprio, fora da nota; B3 em aba separada;
 *  - nada é recalculado: a interface só organiza o que está em window.SEIB_DATA.
 */
(function () {
  'use strict';

  var D = window.SEIB_DATA;
  var main = document.getElementById('main');
  var nav = document.getElementById('abas');
  var drawer = document.getElementById('gaveta');
  var drawerBg = document.getElementById('gaveta-fundo');

  /* ------------------------------------------------------------------ utilidades */
  function e(v) {
    if (v === null || v === undefined) return '';
    return String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function arr(v) { return Array.isArray(v) ? v : []; }
  function obj(v) { return v && typeof v === 'object' && !Array.isArray(v) ? v : {}; }
  function fmt(n) {
    if (n === null || n === undefined || n === '') return '';
    var x = Number(n);
    if (!isFinite(x)) return String(n);
    var a = Math.abs(x), d = a >= 1000 ? 0 : a >= 100 ? 1 : a >= 1 ? 2 : 3;
    return x.toLocaleString('pt-BR', { maximumFractionDigits: d });
  }
  function pct(f) { return f === null || f === undefined ? '—' : Math.round(Number(f) * 100) + '%'; }
  function cut(s, n) { s = s === null || s === undefined ? '' : String(s); return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function splitList(s, sep) {
    if (s === null || s === undefined || s === '') return [];
    return String(s).split(sep).map(function (x) { return x.trim(); }).filter(Boolean);
  }
  function missingBox(key, what) {
    return '<div class="faltando"><strong>Dado ausente:</strong> a chave <code>' + e(key) + '</code> não existe em ' +
      '<code>dashboard_data.js</code>. ' + e(what || 'Este bloco não pode ser exibido.') + '</div>';
  }

  /* ------------------------------------------------------------------ rótulos */
  var ABS = {
    not_disclosed: ['ND', 'não divulgado', 'O documento relevante foi lido e o dado não está lá.'],
    not_applicable: ['NA', 'não aplicável', 'O indicador não faz sentido para o modelo da empresa (decisão da metodologia).'],
    not_collected: ['NC', 'não coletado', 'Ninguém procurou ainda, ou a fonte provável não foi lida.'],
    not_comparable: ['≠', 'não comparável', 'Há valor, mas ele fere uma regra de comparabilidade (perímetro, base, período, definição).'],
    not_verifiable: ['NV', 'não verificável', 'Há valor, mas não se pode confirmar o que ele mede.'],
    estimated: ['EST', 'estimado', 'Valor estimado ou contrafactual; não entra em nota.'],
    in_conflict: ['CF', 'em conflito', 'Valores divergentes para a mesma célula, ainda não resolvidos.']
  };
  var PUB = {
    ranked: ['R', 'ranqueado', 'Ranking e nota: 4 ou mais pares comparáveis.'],
    descriptive: ['D', 'comparação descritiva', 'Exatamente 3 pares: valores lado a lado e distância à mediana, sem posição nem nota.'],
    data_only: ['SD', 'só dados', 'Menos de 3 pares comparáveis (ou todos empatados): só os dados e as limitações.'],
    not_scored: ['—', 'fora da nota', 'Indicador de contexto, risco, divulgação ou materialidade: não pontua.'],
    proxy_not_scored: ['PX', 'proxy — fora da nota', 'Proxy: exibido à parte, sem posição nem nota, não conta para cobertura.'],
    in_progress_not_published: ['…', 'em curso — não publicado', 'Ano posterior ao último exercício encerrado.']
  };
  var COV = {
    confirmed: ['●', 'confirmado'], potential: ['◐', 'potencial'], indirect: ['◇', 'indireto'],
    not_available: ['✕', 'indisponível'], under_investigation: ['?', 'em investigação']
  };
  var COV_ORDER = ['confirmed', 'potential', 'indirect', 'not_available', 'under_investigation'];
  var NATURE = { reported: 'reportado', ai_extracted: 'extraído por IA', calculated: 'calculado', estimated: 'estimado' };
  var NATURE_CODE = { reported: 'REP', ai_extracted: 'IA', calculated: 'CALC', estimated: 'EST' };
  var VERIF = { confirmed: 'confirmado', unverified: 'não verificado', rejected: 'rejeitado' };
  var EVST = { allegation: 'alegação', investigation: 'investigação', decision: 'decisão', confirmed: 'fato confirmado' };
  var EVST_ORDER = ['allegation', 'investigation', 'decision', 'confirmed'];
  var EVTYPE = {
    consumer_practices: 'práticas de consumo', harassment_discrimination: 'assédio e discriminação',
    customer_safety: 'segurança do cliente', labor: 'trabalhista', sanction_fine: 'sanção ou multa',
    governance: 'governança', environmental: 'ambiental', other: 'outro', data_privacy: 'privacidade de dados',
    franchise_dispute: 'disputa com franqueados', corruption_fraud: 'corrupção ou fraude',
    accounting_reporting: 'contabilidade e reporte'
  };
  var DIRECTION = {
    higher_is_better: 'maior é melhor', lower_is_better: 'menor é melhor', not_rankable: 'não ranqueável',
    structured_qualitative: 'qualitativo estruturado', optimal_range: 'faixa ótima', binary: 'binário'
  };
  var CLASSE = {
    context: 'contexto', performance: 'desempenho', process_management: 'processo e gestão', disclosure: 'divulgação',
    auxiliary: 'auxiliar', exposure: 'exposição', risk_event: 'evento de risco', proxy: 'proxy'
  };
  var ELIG = {
    pillar_score: 'nota do pilar', context_only: 'só contexto', not_scored: 'não pontua', materiality_input: 'insumo de materialidade',
    risk_panel: 'painel de risco', disclosure_score: 'nota de divulgação (DDQ)', proxy_not_scored: 'proxy — fora da nota'
  };
  var PILLAR_NAME = { E: 'Ambiental (E)', S: 'Social (S)', G: 'Governança (G)' };
  var PILLAR_STATE = {
    insufficient: 'INSUFICIENTE', scored: 'com nota', not_applicable: 'não aplicável', not_computed: 'não calculado'
  };
  var CATEGORY = { separated: 'cargos separados', combined: 'cargos acumulados' };
  function lab(map, k) { return map[k] || (k === null || k === undefined ? '—' : String(k)); }

  /* ------------------------------------------------------------------ carga e índices */
  if (!D || typeof D !== 'object') {
    main.innerHTML = '<div class="faltando"><strong>Dados não carregados.</strong> O arquivo <code>dashboard_data.js</code> ' +
      'não foi encontrado ao lado de <code>index.html</code> (ou não define <code>window.SEIB_DATA</code>). ' +
      'Gere o dashboard com <code>uv run seib-dashboard</code>.</div>';
    return;
  }
  var P = obj(D.provenance), RULES = obj(D.rules), EX = obj(D._extras);
  var YEARS = arr(RULES.years).length ? arr(RULES.years).slice() : (function () {
    var s = {}; arr(D.cells).forEach(function (c) { if (c.fiscal_year != null) s[c.fiscal_year] = 1; });
    return Object.keys(s).map(Number).sort();
  })();
  var LAST_YEAR = RULES.last_closed_fiscal_year || YEARS[YEARS.length - 1] || null;
  var MIN_COV = RULES.pillar_min_weighted_coverage != null ? Number(RULES.pillar_min_weighted_coverage) : 0.5;
  var ENT = arr(D.entities);
  var ENT_BY = {}; ENT.forEach(function (x) { ENT_BY[x.entity_id] = x; });
  var MAIN_ENT = ENT.filter(function (x) { return x.universe_role === 'universo principal'; });
  if (!MAIN_ENT.length) MAIN_ENT = ENT.slice();
  var FOCAL = 'smartfit';
  var IND = arr(D.indicators);
  var IND_BY = {}; IND.forEach(function (x) { IND_BY[x.indicator_id] = x; });
  var PROXY_BY = {}; arr(D.proxies).forEach(function (x) { PROXY_BY[x.proxy_id] = x; });
  var PILLARS = ['E', 'S', 'G'];

  function entName(id) { return ENT_BY[id] ? ENT_BY[id].display_name : id; }
  function isMainEnt(id) { return ENT_BY[id] && ENT_BY[id].universe_role === 'universo principal'; }
  function indName(id) {
    if (IND_BY[id]) return IND_BY[id].name;
    if (PROXY_BY[id]) return 'Proxy de ' + PROXY_BY[id].original_indicator;
    return id;
  }

  var IDX = { cells: new Map(), b3cells: new Map(), score: new Map(), pillar: new Map(), ddq: new Map(), cov: new Map(), b3score: new Map() };
  function push(map, k, v) { var a = map.get(k); if (a) a.push(v); else map.set(k, [v]); }
  arr(D.cells).forEach(function (c) { push(IDX.cells, c.indicator_id + '|' + c.entity_id + '|' + c.fiscal_year, c); });
  var B3 = obj(D.b3);
  arr(B3.cells).forEach(function (c) { push(IDX.b3cells, c.indicator_id + '|' + c.entity_id + '|' + c.fiscal_year, c); });
  arr(B3.indicator_scores).forEach(function (s) { IDX.b3score.set(s.indicator_id + '|' + s.entity_id + '|' + s.fiscal_year, s); });
  arr(D.indicator_scores).forEach(function (s) { IDX.score.set(s.indicator_id + '|' + s.entity_id + '|' + s.fiscal_year, s); });
  arr(D.pillars).forEach(function (p) { IDX.pillar.set(p.entity_id + '|' + p.fiscal_year + '|' + p.pillar, p); });
  arr(D.ddq).forEach(function (p) { IDX.ddq.set(p.entity_id + '|' + p.fiscal_year, p); });
  arr(EX.coverage_six).forEach(function (r) { IDX.cov.set(r.indicator_id + '|' + r.entity_id + '|' + r.fiscal_year, r); });
  var EVIDX = obj(EX.evidence_index);

  function cellsOf(ind, ent, year, grp) {
    return (grp === 'b3' ? IDX.b3cells : IDX.cells).get(ind + '|' + ent + '|' + year) || [];
  }
  function hasVal(c) {
    return !!c && (c.value_normalized !== null && c.value_normalized !== undefined ||
      (c.value_category !== null && c.value_category !== undefined && c.value_category !== ''));
  }
  function primary(rows) {
    for (var i = 0; i < rows.length; i++) if (rows[i].is_harmonized) return rows[i];
    for (var j = 0; j < rows.length; j++) if (hasVal(rows[j]) && !rows[j].absence_category) return rows[j];
    return rows[0] || null;
  }
  /* O que a célula indicador × empresa × exercício pode mostrar, sem inventar nada. */
  function view(ind, ent, year, grp) {
    var rows = cellsOf(ind, ent, year, grp);
    if (!rows.length) return { kind: 'nodata', rows: rows };
    var p = primary(rows);
    if (p.is_harmonized) {
      if (p.harmonized_status === 'use' && hasVal(p) && !p.absence_category) return { kind: 'value', c: p, rows: rows };
      if (p.absence_category) return { kind: 'absence', cat: p.absence_category, c: p, rows: rows };
      if (p.value_raw) return { kind: 'text', c: p, rows: rows };
      return { kind: 'unexplained', c: p, rows: rows };
    }
    var ok = rows.filter(function (r) { return hasVal(r) && !r.absence_category; });
    if (ok.length) {
      var distinct = {};
      ok.forEach(function (r) { distinct[String(r.value_normalized) + '|' + String(r.value_category) + '|' + String(r.unit_normalized)] = 1; });
      if (Object.keys(distinct).length > 1) return { kind: 'multi', c: ok[0], n: ok.length, rows: rows };
      return { kind: 'published', c: ok[0], n: ok.length, rows: rows };
    }
    var withAbs = rows.filter(function (r) { return r.absence_category; });
    if (withAbs.length) return { kind: 'absence', cat: withAbs[0].absence_category, c: withAbs[0], rows: rows };
    if (p.value_raw) return { kind: 'text', c: p, rows: rows };
    return { kind: 'unexplained', c: p, rows: rows };
  }
  function valText(c) {
    if (c.value_normalized !== null && c.value_normalized !== undefined) return fmt(c.value_normalized);
    return CATEGORY[c.value_category] || String(c.value_category);
  }
  function unitOf(c) {
    var u = c.unit_normalized || '';
    return (u === 'categoria' || u === 'categorical' || u === 'booleano') ? '' : u;
  }
  function absBadge(cat, small) {
    var a = ABS[cat] || ['?', String(cat), ''];
    return '<span class="abs abs-' + e(cat) + '" title="' + e(a[2]) + '"><b>' + e(a[0]) + '</b>' + (small ? '' : ' ' + e(a[1])) + '</span>';
  }
  function pubBadge(st) {
    var a = PUB[st] || ['?', String(st), ''];
    return '<span class="pub pub-' + e(st) + '" title="' + e(a[2]) + '"><b>' + e(a[0]) + '</b> ' + e(a[1]) + '</span>';
  }
  function marks(c) {
    var out = '';
    if (c.nature) out += '<span class="mk mk-' + e(c.nature) + '" title="natureza: ' + e(lab(NATURE, c.nature)) + '">' + e(NATURE_CODE[c.nature] || c.nature) + '</span>';
    if (c.verification_status === 'confirmed') out += '<span class="mk mk-ok" title="verificação: confirmado">✓</span>';
    else if (c.verification_status === 'unverified') out += '<span class="mk mk-nv" title="verificação: não verificado">○</span>';
    else if (c.verification_status) out += '<span class="mk mk-rej" title="verificação: ' + e(lab(VERIF, c.verification_status)) + '">✕</span>';
    return out;
  }
  function evKey(ind, ent, year, grp) { return [ind, ent, year, grp || ''].join('~'); }
  function cellHtml(ind, ent, year, grp) {
    var v = view(ind, ent, year, grp), k = evKey(ind, ent, year, grp), inner;
    if (v.kind === 'value') {
      inner = '<span class="v">' + e(cut(valText(v.c), 34)) + '</span> <span class="u">' + e(unitOf(v.c)) + '</span> ' + marks(v.c);
    } else if (v.kind === 'published') {
      inner = '<span class="v nh">' + e(cut(valText(v.c), 34)) + '</span> <span class="u">' + e(unitOf(v.c)) + '</span> ' + marks(v.c) +
        '<span class="tag-nh" title="Observação publicada que não está na tabela harmonizada: não entra em nota nem em comparação.">não harmonizado' +
        (v.n > 1 ? ' · ' + v.n + ' obs.' : '') + '</span>';
    } else if (v.kind === 'multi') {
      inner = '<span class="txt">' + v.n + ' observações publicadas</span><span class="tag-nh" title="Valores distintos (perímetros, bases ou recortes diferentes), nenhum na tabela harmonizada: a interface não escolhe um deles. Abra a evidência para ver todos.">não harmonizado · valores distintos</span>';
    } else if (v.kind === 'absence') {
      inner = absBadge(v.cat) + (v.c && v.c.value_raw ? '<span class="tag-nh" title="Há valor publicado; veja a evidência.">há valor publicado</span>' : '');
    } else if (v.kind === 'text') {
      inner = '<span class="txt" title="' + e(cut(v.c.value_raw, 400)) + '">texto publicado (ver evidência)</span> ' + marks(v.c);
    } else if (v.kind === 'unexplained') {
      inner = '<span class="abs abs-unk"><b>—</b> ' + e(v.c && v.c.absence_note ? v.c.absence_note : 'sem valor e sem categoria nos dados') + '</span>';
    } else {
      inner = '<span class="abs abs-unk"><b>?</b> sem linha nos dados</span>';
    }
    return '<button type="button" class="cel" data-ev="' + e(k) + '" title="Abrir evidência">' + inner + '</button>';
  }
  /* Estado de publicação do indicador no exercício (regra do grupo, não da empresa). */
  function indState(ind, year) {
    var i, s, c;
    for (i = 0; i < MAIN_ENT.length; i++) {
      s = IDX.score.get(ind + '|' + MAIN_ENT[i].entity_id + '|' + year);
      if (s) return { state: s.publication_state, n_peers: s.n_peers, status: s.indicator_status };
    }
    for (i = 0; i < MAIN_ENT.length; i++) {
      c = primary(cellsOf(ind, MAIN_ENT[i].entity_id, year));
      if (c && c.publication_state) return { state: c.publication_state, n_peers: c.n_peers, status: c.indicator_status };
    }
    return { state: null, n_peers: null, status: null };
  }
  /* v0.4 (auditoria da v0.3): descritivo forçado (V-2), DDQ sem agregado (V-6), pendências (V-12). */
  var V04 = obj(D.v04);
  var FORCED = arr(RULES.force_descriptive).length ? arr(RULES.force_descriptive) : arr(V04.force_descriptive);
  var FORCED_LABEL = 'comparação descritiva — definições não homogêneas';
  function isForced(id) { return FORCED.indexOf(id) >= 0; }
  function pubBadgeI(id, st) {
    if (st === 'descriptive' && isForced(id)) {
      return '<span class="pub pub-descriptive" title="Definições de nível diferentes entre empresas: sem posição, sem nota e fora da cobertura do pilar, mesmo com 4 ou mais pares."><b>D</b> ' + e(FORCED_LABEL) + '</span>';
    }
    return pubBadge(st);
  }
  var DDQ_NO_AGG = RULES.ddq_aggregate_comparison === false;
  var B3_DIV = {}; arr(B3.board_size_divergences).forEach(function (d) { B3_DIV[d.entity_id + '|' + d.fiscal_year] = d.flag; });
  function scoredIndicators(pillar) {
    return IND.filter(function (i) { return i.scoring_eligibility === 'pillar_score' && (!pillar || i.pillar === pillar); });
  }

  /* ------------------------------------------------------------------ estado na URL (hash) */
  var TABS = [
    ['esg', 'Nota ESG e ranking'], ['sens', 'Sensibilidade'], ['tema', 'Painel por tema'], ['nacional', 'Comparação nacional (B3)'], ['visao', 'Visão geral'], ['ranking', 'Ranking por pilar e indicador'], ['comparacao', 'Comparação de indicadores'],
    ['cobertura', 'Matriz de cobertura'], ['evolucao', 'Evolução temporal'], ['ddq', 'Disclosure & Data Quality'],
    ['controversias', 'Controvérsias'], ['evidencias', 'Evidências e fontes'], ['b3', 'B3 — ranking detalhado']
  ];
  function parseHash() {
    var s = location.hash.replace(/^#/, ''), i = s.indexOf('?');
    var tab = i < 0 ? s : s.slice(0, i), q;
    try { q = new URLSearchParams(i < 0 ? '' : s.slice(i + 1)); } catch (err) { q = new URLSearchParams(''); }
    if (!TABS.some(function (t) { return t[0] === tab; })) tab = (D && D.method_v03 && Array.isArray(D.method_v03.esg)) ? 'esg' : 'tema';
    return { tab: tab, q: q };
  }
  function makeHash(tab, q) { var s = q.toString(); return '#' + tab + (s ? '?' + s : ''); }
  function setParams(changes, opts) {
    var st = parseHash(), k;
    for (k in changes) {
      if (changes[k] === null || changes[k] === undefined || changes[k] === '') st.q.delete(k); else st.q.set(k, changes[k]);
    }
    var hsh = makeHash((opts && opts.tab) || st.tab, st.q);
    if (opts && opts.replace) { history.replaceState(null, '', hsh); render(); } else if (location.hash !== hsh) location.hash = hsh;
  }
  function param(q, k, def) { var v = q.get(k); return v === null || v === '' ? def : v; }
  function yearParam(q) {
    var y = Number(param(q, 'ano', LAST_YEAR));
    return YEARS.indexOf(y) >= 0 ? y : LAST_YEAR;
  }

  /* ------------------------------------------------------------------ componentes */
  function stamp(extra) {
    return '<div class="selo"><span class="selo-tag">⚠ PRELIMINAR — não validado</span>' +
      '<span class="selo-v">modelo seib.scoring@' + e(P.engine_version || '?') + ' · configuração ' + e(P.config_version || '?') +
      ' · matriz ' + e(P.matrix_version || P.roles_version || '?') + ' · tabela harmonizada ' + e(P.harmonized_version || '?') + '</span>' +
      (extra ? '<span class="selo-x">' + extra + '</span>' : '') +
      (D.pending_user_approval ? '<span class="selo-x" title="Regras aplicadas sem aprovação explícita do usuário"><b>⚠ ' + e(D.pending_user_approval) + '</b></span>' : '') + '</div>';
  }
  function miniStamp() { return '<span class="selo-mini" title="Resultado preliminar, não validado. Modelo seib.scoring@' + e(P.engine_version || '?') + '">PRELIMINAR · v' + e(P.engine_version || '?') + '</span>'; }
  function sel(name, value, options, label) {
    var h = '<label class="ctl"><span>' + e(label) + '</span><select id="ctl-' + e(name) + '" data-param="' + e(name) + '">';
    options.forEach(function (o) {
      if (o && o.group) {
        h += '<optgroup label="' + e(o.group) + '">';
        o.items.forEach(function (x) { h += '<option value="' + e(x[0]) + '"' + (String(x[0]) === String(value) ? ' selected' : '') + '>' + e(x[1]) + '</option>'; });
        h += '</optgroup>';
      } else {
        h += '<option value="' + e(o[0]) + '"' + (String(o[0]) === String(value) ? ' selected' : '') + '>' + e(o[1]) + '</option>';
      }
    });
    return h + '</select></label>';
  }
  function yearSel(y) { return sel('ano', y, YEARS.map(function (x) { return [x, 'Exercício ' + x]; }), 'Exercício'); }
  function pillarSel(v, withAll) {
    var o = PILLARS.map(function (p) { return [p, PILLAR_NAME[p]]; });
    if (withAll) o.unshift(['', 'Todos os pilares']);
    return sel('pilar', v, o, 'Pilar');
  }
  function entSel(v, name, label, withAll) {
    var o = ENT.map(function (x) { return [x.entity_id, x.display_name + (isMainEnt(x.entity_id) ? '' : ' (ref. complementar)')]; });
    if (withAll) o.unshift(['', withAll]);
    return sel(name || 'empresa', v, o, label || 'Empresa');
  }
  function search(name, v, ph) {
    return '<label class="ctl"><span>Busca</span><input type="search" id="ctl-' + e(name) + '" data-search="' + e(name) + '" value="' + e(v) +
      '" placeholder="' + e(ph) + '" autocomplete="off"></label>';
  }
  function check(name, on, label) {
    return '<label class="ctl chk"><input type="checkbox" id="ctl-' + e(name) + '" data-check="' + e(name) + '"' + (on ? ' checked' : '') + '><span>' + e(label) + '</span></label>';
  }
  function absLegend() {
    return '<div class="legenda"><span class="leg-t">Células sem valor:</span>' + Object.keys(ABS).map(function (k) { return absBadge(k); }).join('') +
      '<span class="leg-t">Marcas:</span><span class="mk mk-reported">REP</span> reportado <span class="mk mk-ai_extracted">IA</span> extraído por IA (não é dado verificado) ' +
      '<span class="mk mk-calculated">CALC</span> calculado <span class="mk mk-ok">✓</span> verificação confirmada <span class="mk mk-nv">○</span> não verificado</div>';
  }
  function entHead(x) {
    return '<th class="' + (x.entity_id === FOCAL ? 'focal' : '') + '">' + e(x.display_name) +
      (x.entity_id === FOCAL ? ' <span class="foco">foco</span>' : '') + (isMainEnt(x.entity_id) ? '' : '<br><span class="ref">ref. complementar</span>') + '</th>';
  }

  /* Tabela com renderização incremental (blocos; completa antes de imprimir). */
  var afterRender = [], incTables = [];
  function incTable(headHtml, rows, rowFn, opts) {
    opts = opts || {};
    var id = 'inc-' + (incTables.length + 1) + '-' + Date.now();
    var chunk = opts.chunk || 80;
    afterRender.push(function () {
      var host = document.getElementById(id);
      if (!host) return;
      var tbody = host.querySelector('tbody'), info = host.querySelector('.inc-info'), wrap = host.querySelector('.rolagem');
      var shown = 0;
      function more(all) {
        var end = all ? rows.length : Math.min(rows.length, shown + chunk), h = '';
        for (var i = shown; i < end; i++) h += rowFn(rows[i], i);
        if (h) tbody.insertAdjacentHTML('beforeend', h);
        shown = end;
        info.innerHTML = rows.length ? 'Mostrando ' + shown + ' de ' + rows.length + ' linha(s)' +
          (shown < rows.length ? ' — <button type="button" class="lnk" data-inc-more="1">mostrar mais</button> · <button type="button" class="lnk" data-inc-all="1">mostrar todas</button>' : '') :
          e(opts.empty || 'Nenhuma linha corresponde aos filtros.');
      }
      more(false);
      wrap.addEventListener('scroll', function () {
        if (shown < rows.length && wrap.scrollTop + wrap.clientHeight > wrap.scrollHeight - 300) more(false);
      });
      host.addEventListener('click', function (ev) {
        if (ev.target.getAttribute('data-inc-more')) more(false);
        if (ev.target.getAttribute('data-inc-all')) more(true);
      });
      incTables.push(function () { if (shown < rows.length) more(true); });
    });
    return '<div class="inc" id="' + id + '"><div class="rolagem' + (opts.cls ? ' ' + opts.cls : '') + '"><table class="tb' + (opts.tcls ? ' ' + opts.tcls : '') + '"><thead>' +
      headHtml + '</thead><tbody></tbody></table></div><div class="inc-info"></div></div>';
  }
  window.addEventListener('beforeprint', function () { incTables.forEach(function (f) { f(); }); });

  /* Barras horizontais em SVG. items: {label, value, text, cols:[..], focal, ref, key} */
  function barChart(items, opts) {
    opts = opts || {};
    var rowH = 24, top = opts.cols ? 20 : 6, W = 900, x0 = 170, bw = 320, H = top + items.length * rowH + 8;
    var vals = items.map(function (i) { return i.value; });
    if (opts.median != null) vals.push(opts.median);
    var mx = Math.max.apply(null, vals.concat([0])), mn = Math.min.apply(null, vals.concat([0]));
    if (mx === mn) mx = mn + 1;
    function X(v) { return x0 + (v - mn) / (mx - mn) * bw; }
    var s = '<svg class="graf barras" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + e(opts.aria || 'Gráfico de barras') + '">';
    if (opts.cols) opts.cols.forEach(function (c, i) { s += '<text class="g-h" x="' + (735 + i * 90) + '" y="12">' + e(c) + '</text>'; });
    s += '<line class="g-eixo" x1="' + X(0) + '" y1="' + (top - 2) + '" x2="' + X(0) + '" y2="' + (H - 6) + '"/>';
    items.forEach(function (it, i) {
      var y = top + i * rowH, a = X(Math.min(0, it.value)), b = X(Math.max(0, it.value));
      s += '<g class="g-row' + (it.focal ? ' focal' : '') + (it.ref ? ' ref' : '') + '"' + (it.key ? ' data-ev="' + e(it.key) + '" tabindex="0" role="button"' : '') + '>' +
        '<rect class="g-hit" x="0" y="' + y + '" width="' + W + '" height="' + rowH + '"/>' +
        '<text class="g-l" x="' + (x0 - 8) + '" y="' + (y + 16) + '" text-anchor="end">' + e(it.label) + (it.focal ? ' ◀' : '') + '</text>' +
        '<rect class="g-bar" x="' + a + '" y="' + (y + 4) + '" width="' + Math.max(1.5, b - a) + '" height="' + (rowH - 8) + '"/>' +
        '<text class="g-v" x="' + (b + 6) + '" y="' + (y + 16) + '">' + e(it.text) + '</text>';
      (it.cols || []).forEach(function (c, j) { s += '<text class="g-c" x="' + (735 + j * 90) + '" y="' + (y + 16) + '">' + e(c) + '</text>'; });
      s += '</g>';
    });
    if (opts.median != null) {
      var xm = X(opts.median);
      s += '<line class="g-med" x1="' + xm + '" y1="' + (top - 2) + '" x2="' + xm + '" y2="' + (H - 6) + '"/>' +
        '<text class="g-medt" x="' + (xm + 3) + '" y="' + (H - 1) + '">mediana ' + e(fmt(opts.median)) + '</text>';
    }
    return s + '</svg>';
  }

  /* Linhas em SVG. series: [{id, name, pts:[{year, value, key, hollow, brk, flag, rest}]}] */
  var SHAPES = ['circle', 'square', 'triangle', 'diamond', 'tri-down', 'cross', 'star'];
  function shape(kind, x, y, cls, hollow) {
    var r = 4.5, c = 'g-pt ' + cls + (hollow ? ' oco' : '');
    if (kind === 'square') return '<rect class="' + c + '" x="' + (x - r) + '" y="' + (y - r) + '" width="' + 2 * r + '" height="' + 2 * r + '"/>';
    if (kind === 'triangle') return '<path class="' + c + '" d="M' + x + ' ' + (y - r - 1) + 'L' + (x + r + 1) + ' ' + (y + r) + 'L' + (x - r - 1) + ' ' + (y + r) + 'Z"/>';
    if (kind === 'tri-down') return '<path class="' + c + '" d="M' + x + ' ' + (y + r + 1) + 'L' + (x + r + 1) + ' ' + (y - r) + 'L' + (x - r - 1) + ' ' + (y - r) + 'Z"/>';
    if (kind === 'diamond') return '<path class="' + c + '" d="M' + x + ' ' + (y - r - 1.5) + 'L' + (x + r + 1.5) + ' ' + y + 'L' + x + ' ' + (y + r + 1.5) + 'L' + (x - r - 1.5) + ' ' + y + 'Z"/>';
    if (kind === 'cross') return '<path class="' + c + ' traco" d="M' + (x - r) + ' ' + (y - r) + 'L' + (x + r) + ' ' + (y + r) + 'M' + (x - r) + ' ' + (y + r) + 'L' + (x + r) + ' ' + (y - r) + '"/>';
    if (kind === 'star') return '<path class="' + c + ' traco" d="M' + (x - r - 1) + ' ' + y + 'L' + (x + r + 1) + ' ' + y + 'M' + x + ' ' + (y - r - 1) + 'L' + x + ' ' + (y + r + 1) + 'M' + (x - r) + ' ' + (y - r) + 'L' + (x + r) + ' ' + (y + r) + 'M' + (x - r) + ' ' + (y + r) + 'L' + (x + r) + ' ' + (y - r) + '"/>';
    return '<circle class="' + c + '" cx="' + x + '" cy="' + y + '" r="' + r + '"/>';
  }
  function niceTicks(mn, mx) {
    if (mn === mx) { mn -= 1; mx += 1; }
    var span = mx - mn, step = Math.pow(10, Math.floor(Math.log10(span / 4))), err = span / 4 / step;
    step *= err >= 7.5 ? 10 : err >= 3.5 ? 5 : err >= 1.5 ? 2 : 1;
    var lo = Math.floor(mn / step) * step, hi = Math.ceil(mx / step) * step, t = [];
    for (var v = lo; v <= hi + step / 2; v += step) t.push(Number(v.toPrecision(12)));
    return t;
  }
  function lineChart(series, years, opts) {
    var W = 900, H = 330, L = 64, R = 150, T = 18, B = 34, all = [];
    series.forEach(function (s) { s.pts.forEach(function (p) { all.push(p.value); }); });
    if (!all.length) return '';
    var ticks = niceTicks(Math.min.apply(null, all), Math.max.apply(null, all)), lo = ticks[0], hi = ticks[ticks.length - 1];
    function X(y) { return years.length < 2 ? L + (W - L - R) / 2 : L + (years.indexOf(y)) / (years.length - 1) * (W - L - R); }
    function Y(v) { return T + (hi - v) / (hi - lo) * (H - T - B); }
    var s = '<svg class="graf linhas" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + e(opts.aria || 'Série temporal') + '">';
    ticks.forEach(function (t) {
      s += '<line class="g-grade" x1="' + L + '" y1="' + Y(t) + '" x2="' + (W - R) + '" y2="' + Y(t) + '"/>' +
        '<text class="g-tk" x="' + (L - 6) + '" y="' + (Y(t) + 4) + '" text-anchor="end">' + e(fmt(t)) + '</text>';
    });
    years.forEach(function (y) { s += '<text class="g-tk" x="' + X(y) + '" y="' + (H - 12) + '" text-anchor="middle">' + y + '</text>'; });
    s += '<text class="g-un" x="' + L + '" y="11">' + e(opts.unit || '') + '</text>';
    var ends = [];
    series.forEach(function (sr) {
      var cls = 's' + sr.ci + (sr.focal ? ' focal' : ''), prev = null;
      sr.pts.forEach(function (p) {
        if (prev && years.indexOf(p.year) - years.indexOf(prev.year) === 1) {
          s += '<line class="g-ln ' + cls + (p.brk ? ' quebra' : '') + '" x1="' + X(prev.year) + '" y1="' + Y(prev.value) + '" x2="' + X(p.year) + '" y2="' + Y(p.value) + '"/>';
        }
        prev = p;
      });
      sr.pts.forEach(function (p) {
        var x = X(p.year), y = Y(p.value), tip = sr.name + ' · ' + p.year + ': ' + fmt(p.value) + ' ' + (opts.unit || '') +
          (p.hollow ? ' · não harmonizado' : '') + (p.brk ? ' · quebra de série (perímetro, base ou unidade mudou)' : '') +
          (p.rest ? ' · valor reapresentado' : '') + (p.flag ? ' · com marcas de comparabilidade' : '');
        s += '<g class="g-ptg" data-ev="' + e(p.key) + '" tabindex="0" role="button"><title>' + e(tip) + '</title>' +
          '<circle class="g-hitc" cx="' + x + '" cy="' + y + '" r="10"/>' + shape(SHAPES[sr.ci % SHAPES.length], x, y, cls, p.hollow);
        var m = (p.brk ? '≠' : '') + (p.rest ? 'R' : '') + (p.flag ? '⚑' : '');
        if (m) s += '<text class="g-mk" x="' + x + '" y="' + (y - 9) + '" text-anchor="middle">' + m + '</text>';
        s += '</g>';
      });
      if (prev) ends.push({ y: Y(prev.value), x: X(prev.year), name: sr.name, cls: cls });
    });
    ends.sort(function (a, b) { return a.y - b.y; });
    for (var i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 13) ends[i].y = ends[i - 1].y + 13;
    ends.forEach(function (en) { s += '<text class="g-end ' + en.cls + '" x="' + (W - R + 10) + '" y="' + (en.y + 4) + '">' + e(en.name) + '</text>'; });
    return s + '</svg>';
  }

  /* ------------------------------------------------------------------ 1. visão geral */
  function pillarCell(ent, year, pl) {
    var p = IDX.pillar.get(ent + '|' + year + '|' + pl);
    if (!p) return '<td class="pil"><span class="abs abs-unk"><b>?</b> sem linha de pilar nos dados</span></td>';
    var cov = p.weighted_coverage, hasScore = p.state === 'scored' && p.score !== null && p.score !== undefined && cov !== null && Number(cov) >= MIN_COV;
    var w = cov === null || cov === undefined ? 0 : Math.max(0, Math.min(100, Number(cov) * 100));
    var h = '<td class="pil">';
    h += hasScore ? '<span class="est est-ok">✔ com nota</span> <span class="nota">' + e(fmt(p.score)) + '</span>'
      : '<span class="est est-ins" title="' + e(p.reason || '') + '">⊘ ' + e(lab(PILLAR_STATE, p.state)) + '</span> <span class="semnota">sem nota</span>';
    h += '<div class="barra" title="cobertura ponderada ' + pct(cov) + ' (mínimo ' + pct(MIN_COV) + ')"><div class="barra-f" style="width:' + w + '%"></div>' +
      '<div class="barra-min" style="left:' + (MIN_COV * 100) + '%"></div></div>';
    h += '<div class="pil-l">cobertura ponderada <b>' + pct(cov) + '</b> (mín. ' + pct(MIN_COV) + ') · unidades com nota <b>' + e(p.n_units_scored) + '</b> de ' + e(p.n_units_total) + '</div>';
    if (p.scored_units) h += '<div class="pil-l">com nota: ' + linkInds(p.scored_units, ent, year) + '</div>';
    if (p.missing_units) h += '<div class="pil-l">falta: ' + linkInds(p.missing_units, ent, year) + '</div>';
    if (p.withdrawn_units) h += '<div class="pil-l">retirado (todos empatam): ' + linkInds(p.withdrawn_units, ent, year) + '</div>';
    if (hasScore && p.pivotal_units) h += '<div class="pil-l pil-res"><b>⚠ ressalva — nota no limite:</b> sem qualquer uma de ' + linkInds(p.pivotal_units, ent, year) + ' o pilar ficaria insuficiente</div>';
    if (hasScore && p.low_discrimination_units) h += '<div class="pil-l pil-res"><b>⚠ ressalva — baixa discriminação:</b> ' + linkInds(p.low_discrimination_units, ent, year) + ' quase não diferencia as empresas (nota com até 2 valores entre os pares)</div>';
    return h + '</td>';
  }
  function linkInds(csv, ent, year) {
    return splitList(csv, ',').map(function (id) {
      return '<button type="button" class="lnk" data-ev="' + e(evKey(id, ent, year)) + '" title="' + e(indName(id)) + '">' + e(id) + '</button>';
    }).join(' ');
  }
  function renderVisao(q) {
    var y = yearParam(q), h = '';
    h += '<div class="painel-h"><h1>Visão geral — exercício ' + y + '</h1>' + stamp() + '</div>';
    h += '<div class="filtros">' + yearSel(y) + '<span class="nota-f">Universo principal: seis redes de academias. Life Time é referência complementar (posicionada, não define postos).</span></div>';

    if (!Array.isArray(D.pillars)) h += missingBox('pillars');
    else {
      h += '<section class="bloco"><h2>Pilares ESG por empresa ' + miniStamp() + '</h2>';
      h += '<p class="expl">Pilar com cobertura ponderada abaixo de ' + pct(MIN_COV) + ' fica <b>insuficiente</b>: mostra-se a cobertura e o que falta, nunca um número de nota. ' +
        'Não há nota ESG consolidada com pilar insuficiente.</p>';
      h += '<div class="resumo-pil">';
      PILLARS.forEach(function (pl) {
        var n = { ranked: [], descriptive: [], data_only: [] };
        scoredIndicators(pl).forEach(function (i) { var st = indState(i.indicator_id, y).state; if (n[st]) n[st].push(i.indicator_id); });
        h += '<div class="rp"><b>' + e(PILLAR_NAME[pl]) + '</b> — indicadores pontuáveis no grupo: ' +
          '<span class="pub pub-ranked"><b>R</b> ' + n.ranked.length + ' ranqueado(s)</span> ' + e(n.ranked.join(', ')) +
          ' <span class="pub pub-descriptive"><b>D</b> ' + n.descriptive.length + ' descritivo(s)</span> ' + e(n.descriptive.map(function (x) { return isForced(x) ? x + ' (' + FORCED_LABEL + ')' : x; }).join(', ')) +
          ' <span class="pub pub-data_only"><b>SD</b> ' + n.data_only.length + ' só dados</span> ' +
          '<a class="lnk" href="' + makeHash('ranking', new URLSearchParams({ ano: y, pilar: pl })) + '">ver ranking</a></div>';
      });
      h += '</div><div class="rolagem auto"><table class="tb visao"><thead><tr><th>Empresa</th>' +
        PILLARS.map(function (pl) { return '<th>' + e(PILLAR_NAME[pl]) + '</th>'; }).join('') + '<th>Origem</th></tr></thead><tbody>';
      ENT.forEach(function (x) {
        h += '<tr class="' + (x.entity_id === FOCAL ? 'focal' : '') + (isMainEnt(x.entity_id) ? '' : ' ref') + '"><th class="emp">' + e(x.display_name) +
          (x.entity_id === FOCAL ? ' <span class="foco">foco</span>' : '') + (isMainEnt(x.entity_id) ? '' : '<br><span class="ref">ref. complementar</span>') + '</th>';
        PILLARS.forEach(function (pl) { h += pillarCell(x.entity_id, y, pl); });
        h += '<td><a class="lnk" href="' + makeHash('evidencias', new URLSearchParams({ ano: y, empresa: x.entity_id })) + '">de onde vem</a></td></tr>';
      });
      h += '</tbody></table></div></section>';
    }

    h += '<section class="bloco"><h2>Disclosure &amp; Data Quality por componente ' + miniStamp() + '</h2>' +
      '<p class="expl">Saída separada: não é desempenho e não entra em nenhuma nota. Sem ranking de DDQ entre empresas. ' +
      '<a class="lnk" href="' + makeHash('ddq', new URLSearchParams({ ano: y })) + '">ver detalhes</a></p>';
    h += Array.isArray(D.ddq) ? ddqTable(ENT.map(function (x) { return [x.entity_id, y]; }), false) : missingBox('ddq');
    h += '</section>';

    h += '<section class="bloco"><h2>Controvérsias por status de evidência ' + miniStamp() + '</h2>';
    var C = obj(D.controversies);
    if (!Array.isArray(C.events)) h += missingBox('controversies.events');
    else {
      h += '<div class="alerta"><b>Não comparável entre empresas.</b> ' + e(C.comparability || 'A contagem depende da cobertura da busca.') +
        ' Quem divulga mais, ou foi mais pesquisado, parece pior. Contagem de todos os eventos registrados (todas as datas), não do exercício.</div>';
      var by = {}; C.events.forEach(function (ev) { by[ev.entity_id] = by[ev.entity_id] || {}; by[ev.entity_id][ev.evidence_status] = (by[ev.entity_id][ev.evidence_status] || 0) + 1; });
      var ids = ENT.map(function (x) { return x.entity_id; });
      Object.keys(by).forEach(function (k) { if (ids.indexOf(k) < 0) ids.push(k); });
      h += '<div class="rolagem auto"><table class="tb"><thead><tr><th>Empresa</th>' + EVST_ORDER.map(function (s) { return '<th class="num">' + e(EVST[s]) + '</th>'; }).join('') +
        '<th class="num">Total registrado</th><th></th></tr></thead><tbody>';
      ids.forEach(function (id) {
        var b = by[id] || {}, tot = 0;
        h += '<tr class="' + (id === FOCAL ? 'focal' : '') + '"><th class="emp">' + e(entName(id)) + (ENT_BY[id] ? '' : ' <span class="ref">análise complementar</span>') + '</th>';
        EVST_ORDER.forEach(function (s) { tot += b[s] || 0; h += '<td class="num">' + (b[s] ? b[s] : '<span class="zero" title="nenhum evento registrado neste status; não significa ausência de eventos">nenhum registrado</span>') + '</td>'; });
        h += '<td class="num">' + (tot || '<span class="zero">nenhum registrado</span>') + '</td><td><a class="lnk" href="' + makeHash('controversias', new URLSearchParams({ empresa: id })) + '">ver eventos</a></td></tr>';
      });
      h += '</tbody></table></div>';
    }
    h += '</section>';
    return h;
  }

  /* ------------------------------------------------------------------ 2. ranking */
  function reasonOf(v) {
    var c = v.c || {};
    if (c.exclusion_reason && c.exclusion_reason !== 'ausente') return c.exclusion_reason;
    if (c.absence_note) return c.absence_note;
    if (v.kind === 'absence' && ABS[v.cat]) return ABS[v.cat][2];
    return '';
  }
  function proxyBlock(ind, year) {
    var px = arr(IND_BY[ind] && IND_BY[ind].proxies);
    if (!px.length) return '';
    var h = '<div class="proxies"><div class="px-h"><span class="pub pub-proxy_not_scored"><b>PX</b> Proxies — fora da nota</span> ' +
      'Não substituem ' + e(ind) + ', não têm posição nem nota e não contam para a cobertura.</div>';
    px.forEach(function (pid) {
      var p = PROXY_BY[pid] || {};
      h += '<div class="px"><div><b>' + e(pid) + '</b> — ' + e(p.definition || '') + ' <span class="u">[' + e(p.unit || '') + ']</span></div>' +
        '<div class="px-w">Por que não é o original: ' + e(p.why_not_original || 'não informado nos dados') + '</div><div class="px-c">';
      ENT.forEach(function (x) { h += '<div class="px-e"><span class="px-n">' + e(x.display_name) + '</span>' + cellHtml(pid, x.entity_id, year) + '</div>'; });
      h += '</div></div>';
    });
    return h + '</div>';
  }
  function indicatorCard(ind, y) {
    var st = indState(ind.indicator_id, y), id = ind.indicator_id;
    var vs = ENT.map(function (x) { return { ent: x, v: view(id, x.entity_id, y) }; });
    var withVal = vs.filter(function (o) { return o.v.kind === 'value'; });
    var numeric = withVal.filter(function (o) { return o.v.c.value_normalized !== null && o.v.c.value_normalized !== undefined; });
    var others = vs.filter(function (o) { return o.v.kind !== 'value'; });
    var unit = withVal.length ? unitOf(withVal[0].v.c) : (ind.target_unit || '');
    var h = '<article class="cartao" id="ind-' + e(id) + '"><header><h3>' + e(id) + ' — ' + e(ind.name) + '</h3>' + pubBadgeI(id, st.state) + miniStamp() +
      '<span class="meta">' + e(ind.theme) + ' · ' + e(lab(DIRECTION, ind.comparison_type)) + ' · unidade: ' + e(unit || 'não informada') +
      ' · pares comparáveis: <b>' + e(st.n_peers === null || st.n_peers === undefined ? '—' : st.n_peers) + '</b>' +
      (st.status === 'dropped_all_tied' ? ' · <b>retirado: todos os pares empatam</b>' : '') + '</span></header>';

    if (st.state === 'ranked' && numeric.length) {
      var ranked = numeric.filter(function (o) { return o.v.c.position !== null && o.v.c.position !== undefined && o.v.c.score !== null && o.v.c.score !== undefined; });
      var unranked = numeric.filter(function (o) { return ranked.indexOf(o) < 0; });
      ranked.sort(function (a, b) { return a.v.c.position - b.v.c.position; });
      var items = ranked.map(function (o) {
        return { label: o.ent.display_name + (isMainEnt(o.ent.entity_id) ? '' : ' (ref.)'), value: o.v.c.value_normalized, text: fmt(o.v.c.value_normalized) + ' ' + unit,
          cols: [o.v.c.position + 'º' + (isMainEnt(o.ent.entity_id) ? '' : ' (posic.)'), fmt(o.v.c.score)], focal: o.ent.entity_id === FOCAL, ref: !isMainEnt(o.ent.entity_id), key: evKey(id, o.ent.entity_id, y) };
      }).concat(unranked.map(function (o) {
        return { label: o.ent.display_name + (isMainEnt(o.ent.entity_id) ? '' : ' (ref.)'), value: o.v.c.value_normalized, text: fmt(o.v.c.value_normalized) + ' ' + unit,
          cols: ['sem posição', 'sem nota'], focal: o.ent.entity_id === FOCAL, ref: true, key: evKey(id, o.ent.entity_id, y) };
      }));
      h += '<p class="expl">Valor bruto na unidade, ordenado na direção favorável (' + e(lab(DIRECTION, ind.comparison_type)) + '). Nota = percentil por posto médio entre ' + e(st.n_peers) +
        ' pares: exagera diferenças pequenas — leia sempre o valor bruto.</p>' + barChart(items, { cols: ['Posição', 'Nota (0–100)'], aria: 'Ranking de ' + id });
    } else if (st.state === 'descriptive' && numeric.length) {
      var med = null; numeric.forEach(function (o) { if (o.v.c.peer_median !== null && o.v.c.peer_median !== undefined) med = o.v.c.peer_median; });
      h += (isForced(id) ? '<p class="expl"><b>' + e(FORCED_LABEL) + '.</b> ' + e(st.n_peers) + ' pares com valor, mas cada empresa publica um nível diferente: valores lado a lado, <b>sem posição e sem nota</b>; não conta para o pilar. Definição e n de cada empresa:</p><ul class="flags">' +
          numeric.map(function (o) { var sc = IDX.score.get(id + '|' + o.ent.entity_id + '|' + y) || {}; return '<li><b>' + e(o.ent.display_name) + '</b>: ' + e(sc.descriptive_note || 'definição não informada nos dados') + '</li>'; }).join('') + '</ul>'
        : '<p class="expl">Comparação descritiva (3 pares): valores lado a lado na ordem fixa das empresas, <b>sem posição e sem nota</b>; não conta para o pilar.</p>') +
        barChart(numeric.map(function (o) {
          var d = o.v.c.distance_to_median;
          return { label: o.ent.display_name + (isMainEnt(o.ent.entity_id) ? '' : ' (ref.)'), value: o.v.c.value_normalized, text: fmt(o.v.c.value_normalized) + ' ' + unit,
            cols: [d === null || d === undefined ? '—' : (d > 0 ? '+' : '') + fmt(d)], focal: o.ent.entity_id === FOCAL, ref: !isMainEnt(o.ent.entity_id), key: evKey(id, o.ent.entity_id, y) };
        }), { cols: ['Dif. à mediana'], median: med, aria: 'Comparação descritiva de ' + id });
    } else {
      h += '<p class="expl">' + (st.state === 'descriptive' ? 'Comparação descritiva de categorias (sem posição e sem nota).' :
        (st.status === 'dropped_all_tied' ? 'Só dados: todos os pares empatam, e o indicador é retirado do exercício (não conta como pontuado).' : 'Só dados: pares comparáveis insuficientes para comparar.') + ' Abaixo, quem tem dado e por que os outros não.') + '</p>';
      others = vs;
    }
    if (others.length) {
      h += '<table class="tb quem"><thead><tr><th>Empresa</th><th>Dado disponível</th><th>Por que não entra na comparação</th></tr></thead><tbody>';
      others.forEach(function (o) {
        h += '<tr class="' + (o.ent.entity_id === FOCAL ? 'focal' : '') + '"><th class="emp">' + e(o.ent.display_name) + (isMainEnt(o.ent.entity_id) ? '' : ' <span class="ref">ref.</span>') + '</th><td>' +
          cellHtml(id, o.ent.entity_id, y) + '</td><td class="motivo">' + e(cut(reasonOf(o.v), 260) || (o.v.kind !== 'value' ? '—' : !isMainEnt(o.ent.entity_id) ? 'referência complementar: valor exibido, não conta como par' :
            st.status === 'dropped_all_tied' ? 'valor exibido; indicador retirado do exercício porque todos os pares empatam' : 'há valor elegível, mas o grupo não atingiu o mínimo de pares comparáveis')) + '</td></tr>';
      });
      h += '</tbody></table>';
    }
    return h + proxyBlock(id, y) + '</article>';
  }
  /* ------------------------------------------------------------------ 0. painel por tema
     Decisão do usuário (2026-11-17): a entrega principal é a comparação por tema, sem nota única
     nos pilares que não fecham. Cada tema mostra o que existe: ranking (>= 4 pares), comparação
     descritiva (3) ou só dados, e a lacuna de divulgação explícita. Nada é calculado aqui. */
  var ABS_SHORT = { not_disclosed: 'não divulga', not_collected: 'não coletado', not_comparable: 'não comparável',
    not_applicable: 'não aplicável', not_verifiable: 'não verificável', estimated: 'estimado', in_conflict: 'em conflito' };
  function temaCell(ind, ent, year, st) {
    var v = view(ind, ent, year), s = IDX.score.get(ind + '|' + ent + '|' + year), inner;
    if (v.kind === 'value') {
      inner = '<span class="v">' + e(cut(valText(v.c), 28)) + '</span> <span class="u">' + e(unitOf(v.c)) + '</span>';
      if (st === 'ranked' && s && s.position !== null && s.position !== undefined) inner += ' <span class="pos" title="posição entre os pares com valor">' + e(s.position) + 'º</span>';
    } else if (v.kind === 'absence') {
      inner = absBadge(v.cat) + (v.c && v.c.value_raw ? '<span class="tag-nh" title="Há valor publicado, fora da comparação; veja a evidência.">há valor</span>' : '');
    } else if (v.kind === 'published' || v.kind === 'multi' || v.kind === 'text') {
      inner = '<span class="txt">publicado, fora da comparação</span>';
    } else {
      inner = '<span class="abs abs-unk"><b>—</b> sem dado</span>';
    }
    return '<button type="button" class="cel" data-ev="' + e(evKey(ind, ent, year)) + '" title="Abrir evidência">' + inner + '</button>';
  }
  function temaTally(ind, year) {
    var t = { value: 0, abs: {} };
    MAIN_ENT.forEach(function (x) {
      var v = view(ind, x.entity_id, year);
      if (v.kind === 'value') t.value++;
      else if (v.kind === 'absence') t.abs[v.cat] = (t.abs[v.cat] || 0) + 1;
      else t.abs.not_collected = (t.abs.not_collected || 0) + 1;
    });
    return t;
  }
  function temaLeitura(ind, year, st) {
    var t = temaTally(ind, year), n = MAIN_ENT.length, parts = [];
    Object.keys(t.abs).sort(function (a, b) { return t.abs[b] - t.abs[a]; }).forEach(function (k) { parts.push(t.abs[k] + ' ' + (ABS_SHORT[k] || k)); });
    var txt = t.value + ' de ' + n + ' com valor comparável' + (parts.length ? '; ' + parts.join(', ') : '');
    if (st.status === 'dropped_all_tied') txt += '. Todas as que têm valor empatam: não diferencia';
    return txt;
  }
  function renderTema(q) {
    var y = yearParam(q), h = '';
    h += '<div class="painel-h"><h1>Painel por tema — exercício ' + y + '</h1>' + stamp() + '</div>';
    h += '<div class="filtros">' + yearSel(y) + '<span class="nota-f">Seis redes de academias. Clique em qualquer célula para ver documento, página e trecho.</span></div>';
    if (!Array.isArray(D.cells)) return h + missingBox('cells');
    h += '<section class="bloco"><p class="expl"><b>Como ler.</b> Este painel compara as empresas tema a tema, sem resumir tudo em uma nota. ' +
      'Indicador com ' + e(RULES.ranking_min_peers || 4) + ' ou mais empresas comparáveis tem <b>ranking</b>; com ' + e(RULES.descriptive_peers || 3) +
      ', <b>comparação descritiva</b> (valores lado a lado, sem posição); com menos, <b>só dados</b>. ' +
      'Ausência de divulgação não é desempenho ruim: aparece como lacuna, nunca como zero.</p></section>';
    PILLARS.forEach(function (pl) {
      var inds = scoredIndicators(pl), themes = uniq(inds.map(function (i) { return i.theme; }));
      var cnt = { ranked: 0, descriptive: 0, data_only: 0 };
      inds.forEach(function (i) { var st = indState(i.indicator_id, y).state; if (cnt[st] !== undefined) cnt[st]++; else cnt.data_only++; });
      h += '<section class="bloco"><h2>' + e(PILLAR_NAME[pl]) + ' ' + miniStamp() + '</h2>';
      h += '<p class="expl">' + inds.length + ' indicadores de desempenho comparável em ' + themes.length + ' tema(s): <b>' + cnt.ranked + '</b> com ranking, <b>' +
        cnt.descriptive + '</b> em comparação descritiva, <b>' + cnt.data_only + '</b> só com dados. ';
      var withScore = MAIN_ENT.filter(function (x) {
        var p = IDX.pillar.get(x.entity_id + '|' + y + '|' + pl);
        return p && p.state === 'scored' && p.score !== null && p.score !== undefined && Number(p.weighted_coverage) >= MIN_COV;
      });
      h += withScore.length ? 'Há nota de pilar para ' + withScore.length + ' de ' + MAIN_ENT.length + ' empresas (ver <a class="lnk" href="' + makeHash('visao', new URLSearchParams({ ano: y })) + '">Visão geral</a>, com ressalvas).'
        : '<b>Sem nota de pilar:</b> a cobertura fica abaixo de ' + pct(MIN_COV) + ' para todas as empresas.';
      h += '</p>';
      themes.forEach(function (th) {
        var ti = inds.filter(function (i) { return i.theme === th; });
        h += '<h3 class="tema-h">' + e(th) + '</h3><div class="rolagem auto"><table class="tb tema"><thead><tr><th>Indicador</th><th>Leitura</th>';
        MAIN_ENT.forEach(function (x) { h += '<th class="' + (x.entity_id === FOCAL ? 'focal' : '') + '">' + e(x.display_name) + '</th>'; });
        h += '</tr></thead><tbody>';
        ti.forEach(function (i) {
          var st = indState(i.indicator_id, y);
          h += '<tr><th scope="row"><span class="idc">' + e(i.indicator_id) + '</span> ' + e(i.name) + '<div class="ref">' + e(lab(DIRECTION, i.comparison_type)) + '</div></th>';
          h += '<td>' + pubBadgeI(i.indicator_id, st.state || 'data_only') + '<div class="ref">' + e(temaLeitura(i.indicator_id, y, st)) + '</div></td>';
          MAIN_ENT.forEach(function (x) { h += '<td class="' + (x.entity_id === FOCAL ? 'focal' : '') + '">' + temaCell(i.indicator_id, x.entity_id, y, st.state) + '</td>'; });
          h += '</tr>';
        });
        h += '</tbody></table></div>';
        var others = IND.filter(function (i) { return i.pillar === pl && i.theme === th && i.scoring_eligibility !== 'pillar_score'; });
        if (others.length) {
          h += '<details class="tema-ctx"><summary>Outros ' + others.length + ' indicadores do tema (contexto, risco e divulgação; fora da comparação)</summary><div class="rolagem auto"><table class="tb tema"><thead><tr><th>Indicador</th><th>Papel</th>';
          MAIN_ENT.forEach(function (x) { h += '<th class="' + (x.entity_id === FOCAL ? 'focal' : '') + '">' + e(x.display_name) + '</th>'; });
          h += '</tr></thead><tbody>';
          others.forEach(function (i) {
            h += '<tr><th scope="row"><span class="idc">' + e(i.indicator_id) + '</span> ' + e(i.name) + '</th><td>' + e(lab(ELIG, i.scoring_eligibility)) + '</td>';
            MAIN_ENT.forEach(function (x) { h += '<td class="' + (x.entity_id === FOCAL ? 'focal' : '') + '">' + cellHtml(i.indicator_id, x.entity_id, y) + '</td>'; });
            h += '</tr>';
          });
          h += '</tbody></table></div></details>';
        }
      });
      var rest = uniq(IND.filter(function (i) { return i.pillar === pl && themes.indexOf(i.theme) < 0; }).map(function (i) { return i.theme; }));
      if (rest.length) h += '<p class="ref">Temas deste pilar sem indicador de desempenho comparável: ' + e(rest.join('; ')) + '. Os dados estão em <a class="lnk" href="' + makeHash('cobertura', new URLSearchParams({ ano: y })) + '">Matriz de cobertura</a>.</p>';
      h += '</section>';
    });
    return h;
  }

  function renderRanking(q) {
    var y = yearParam(q), pl = param(q, 'pilar', 'E');
    if (PILLARS.indexOf(pl) < 0) pl = 'E';
    var inds = scoredIndicators(pl), h = '';
    h += '<div class="painel-h"><h1>Ranking por pilar e indicador — ' + e(PILLAR_NAME[pl]) + ', exercício ' + y + '</h1>' + stamp() + '</div>';
    h += '<div class="filtros">' + yearSel(y) + pillarSel(pl) + '<span class="nota-f">≥ ' + e(RULES.ranking_min_peers || 4) + ' pares: ranking e nota · exatamente ' +
      e(RULES.descriptive_peers || 3) + ': comparação descritiva · menos: só dados.</span></div>';
    if (!Array.isArray(D.cells)) return h + missingBox('cells');
    if (!inds.length) return h + '<div class="faltando">Nenhum indicador pontuável deste pilar em <code>indicators</code>.</div>';
    h += '<section class="bloco"><h2>Estado do pilar por empresa</h2><div class="chips">';
    ENT.forEach(function (x) {
      var p = IDX.pillar.get(x.entity_id + '|' + y + '|' + pl);
      var ok = p && p.state === 'scored' && p.score !== null && p.score !== undefined && Number(p.weighted_coverage) >= MIN_COV;
      h += '<span class="chip' + (x.entity_id === FOCAL ? ' focal' : '') + '"><b>' + e(x.display_name) + '</b> ' +
        (p ? (ok ? '✔ nota ' + e(fmt(p.score)) : '⊘ ' + e(lab(PILLAR_STATE, p.state)) + ' — sem nota') + ' · cobertura ' + pct(p.weighted_coverage) : 'sem linha de pilar') + '</span>';
    });
    h += '</div></section>';
    h += '<section class="bloco"><h2>Indicadores pontuáveis do pilar</h2><div class="rolagem auto"><table class="tb"><thead><tr><th>ID</th><th>Indicador</th><th>Tema</th><th>Direção</th><th>Estado de publicação</th><th class="num">Pares</th></tr></thead><tbody>';
    inds.forEach(function (i) {
      var st = indState(i.indicator_id, y);
      h += '<tr><td><a class="lnk" href="#ind-' + e(i.indicator_id) + '" data-scroll="ind-' + e(i.indicator_id) + '">' + e(i.indicator_id) + '</a></td><td>' + e(i.name) + '</td><td>' + e(i.theme) +
        '</td><td>' + e(lab(DIRECTION, i.comparison_type)) + '</td><td>' + pubBadgeI(i.indicator_id, st.state) + (st.status === 'dropped_all_tied' ? ' <span class="ref">todos empatam: retirado</span>' : '') +
        '</td><td class="num">' + e(st.n_peers === null || st.n_peers === undefined ? '—' : st.n_peers) + '</td></tr>';
    });
    h += '</tbody></table></div></section>';
    var order = { ranked: 0, descriptive: 1, data_only: 2 };
    inds.slice().sort(function (a, b) {
      var sa = order[indState(a.indicator_id, y).state], sb = order[indState(b.indicator_id, y).state];
      return (sa === undefined ? 3 : sa) - (sb === undefined ? 3 : sb);
    }).forEach(function (i) { h += indicatorCard(i, y); });
    return h;
  }

  /* ------------------------------------------------------------------ 3. comparação */
  function uniq(list) { var s = {}, o = []; list.forEach(function (v) { if (v !== null && v !== undefined && !s[v]) { s[v] = 1; o.push(v); } }); return o; }
  function renderComparacao(q) {
    var y = yearParam(q), pl = param(q, 'pilar', ''), tema = param(q, 'tema', ''), cl = param(q, 'classe', ''), el = param(q, 'eleg', ''),
      es = param(q, 'estado', ''), ver = param(q, 'verif', ''), txt = param(q, 'busca', ''), sv = param(q, 'comvalor', '') === '1';
    var h = '<div class="painel-h"><h1>Comparação de indicadores — exercício ' + y + '</h1>' + stamp() + '</div>';
    if (!Array.isArray(D.cells) || !IND.length) return h + missingBox(IND.length ? 'cells' : 'indicators');
    var temas = uniq(IND.filter(function (i) { return !pl || i.pillar === pl; }).map(function (i) { return i.theme; }));
    h += '<div class="filtros">' + yearSel(y) + pillarSel(pl, true) +
      sel('tema', tema, [['', 'Todos os temas']].concat(temas.map(function (t) { return [t, t]; })), 'Tema') +
      sel('classe', cl, [['', 'Todas as classes']].concat(uniq(IND.map(function (i) { return i['class']; })).map(function (c) { return [c, lab(CLASSE, c)]; })), 'Classe') +
      sel('eleg', el, [['', 'Toda elegibilidade']].concat(uniq(IND.map(function (i) { return i.scoring_eligibility; })).map(function (c) { return [c, lab(ELIG, c)]; })), 'Elegibilidade') +
      sel('estado', es, [['', 'Todos os estados'], ['ranked', 'ranqueado'], ['descriptive', 'comparação descritiva'], ['data_only', 'só dados'], ['not_scored', 'fora da nota']], 'Estado de publicação') +
      sel('verif', ver, [['', 'Qualquer verificação'], ['confirmed', 'com valor confirmado'], ['unverified', 'com valor não verificado'], ['none', 'sem observação']], 'Verificação') +
      search('busca', txt, 'ID, nome ou definição') + check('comvalor', sv, 'só linhas com algum valor') + '</div>' + absLegend();
    var needle = txt.toLowerCase();
    var rows = IND.filter(function (i) {
      if (pl && i.pillar !== pl) return false;
      if (tema && i.theme !== tema) return false;
      if (cl && i['class'] !== cl) return false;
      if (el && i.scoring_eligibility !== el) return false;
      if (needle && (i.indicator_id + ' ' + i.name + ' ' + (i.definition || '') + ' ' + i.theme).toLowerCase().indexOf(needle) < 0) return false;
      var st = indState(i.indicator_id, y).state || 'not_scored';
      if (es && st !== es) return false;
      if (ver || sv) {
        var vsts = [], any = false;
        ENT.forEach(function (x) {
          cellsOf(i.indicator_id, x.entity_id, y).forEach(function (c) { if (c.verification_status) vsts.push(c.verification_status); if (hasVal(c)) any = true; });
        });
        if (sv && !any) return false;
        if (ver === 'none' && vsts.length) return false;
        if (ver && ver !== 'none' && vsts.indexOf(ver) < 0) return false;
      }
      return true;
    });
    h += '<section class="bloco"><h2>Matriz de desempenho: ' + rows.length + ' de ' + IND.length + ' indicadores ' + miniStamp() + '</h2>' +
      '<p class="expl">Valor harmonizado na unidade, ou a categoria de ausência. Clique na célula para abrir a evidência. Nenhuma célula vazia significa zero.</p>';
    h += incTable('<tr><th>ID</th><th class="col-ind">Indicador</th><th>Estado</th>' + ENT.map(entHead).join('') + '</tr>', rows, function (i) {
      var st = indState(i.indicator_id, y);
      var r = '<tr><td class="id">' + e(i.indicator_id) + '</td><td class="col-ind"><span title="' + e(i.definition || '') + '">' + e(i.name) + '</span><br><span class="ref">' +
        e(i.pillar) + ' · ' + e(i.theme) + ' · ' + e(lab(CLASSE, i['class'])) + ' · ' + e(lab(ELIG, i.scoring_eligibility)) + '</span></td><td>' + pubBadge(st.state || 'not_scored') + '</td>';
      ENT.forEach(function (x) { r += '<td class="' + (x.entity_id === FOCAL ? 'focal' : '') + '">' + cellHtml(i.indicator_id, x.entity_id, y) + '</td>'; });
      return r + '</tr>';
    }, { chunk: 40, tcls: 'matriz' });
    h += '</section>';

    var px = arr(D.proxies).filter(function (p) {
      var o = IND_BY[p.original_indicator];
      if (pl && (!o || o.pillar !== pl)) return false;
      if (needle && (p.proxy_id + ' ' + p.original_indicator + ' ' + (p.definition || '')).toLowerCase().indexOf(needle) < 0) return false;
      return true;
    });
    h += '<section class="bloco proxies-sec"><h2><span class="pub pub-proxy_not_scored"><b>PX</b> Proxies — fora da nota</span> ' + px.length + ' métrica(s) alternativa(s) ' + miniStamp() + '</h2>' +
      '<p class="expl">Bloco próprio: um proxy nunca substitui o indicador original, não tem posição nem nota e não aumenta a cobertura.</p>';
    if (!Array.isArray(D.proxies)) h += missingBox('proxies');
    else {
      h += '<div class="rolagem auto"><table class="tb matriz"><thead><tr><th>Proxy</th><th>Original</th><th class="col-ind">Definição e por que não é o original</th>' + ENT.map(entHead).join('') + '</tr></thead><tbody>';
      px.forEach(function (p) {
        h += '<tr><td class="id">' + e(p.proxy_id) + '</td><td class="id">' + e(p.original_indicator) + '</td><td class="col-ind">' + e(p.definition) + ' <span class="u">[' + e(p.unit) + ']</span><br><span class="ref">' +
          e(p.why_not_original) + '</span></td>';
        ENT.forEach(function (x) { h += '<td>' + cellHtml(p.proxy_id, x.entity_id, y) + '</td>'; });
        h += '</tr>';
      });
      h += '</tbody></table></div>';
    }
    return h + '</section>';
  }

  /* ------------------------------------------------------------------ 4. cobertura */
  function covOf(ind, ent, year) {
    var r = IDX.cov.get(ind + '|' + ent + '|' + year);
    if (r) return r.coverage_status;
    var c = primary(cellsOf(ind, ent, year));
    return c ? c.coverage_status : null;
  }
  function covBadge(st) {
    if (!st) return '<span class="cov cov-none"><b>—</b> sem estado nos dados</span>';
    var a = COV[st] || ['?', st];
    return '<span class="cov cov-' + e(st) + '"><b>' + e(a[0]) + '</b> ' + e(a[1]) + '</span>';
  }
  function renderCobertura(q) {
    var y = yearParam(q), pl = param(q, 'pilar', ''), fs = param(q, 'cob', '');
    var h = '<div class="painel-h"><h1>Matriz de cobertura — exercício ' + y + '</h1>' + stamp() + '</div>';
    if (!IND.length) return h + missingBox('indicators');
    h += '<div class="filtros">' + yearSel(y) + pillarSel(pl, true) +
      sel('cob', fs, [['', 'Todos os estados']].concat(COV_ORDER.map(function (s) { return [s, COV[s][1]]; })), 'Linhas com ao menos um') +
      '<span class="nota-f">Cobertura é independente do desempenho: diz se o dado existe e foi localizado, não se é bom. "Potencial" não é "confirmado".' +
      (IDX.cov.size ? '' : ' Fonte: estado de cobertura de cada célula (a tabela coverage_matrix_six não foi anexada).') + '</span></div>';
    h += '<div class="legenda"><span class="leg-t">Estados:</span>' + COV_ORDER.map(covBadge).join('') + '</div>';
    var inds = IND.filter(function (i) { return !pl || i.pillar === pl; });
    var totE = {}, totP = {};
    MAIN_ENT.forEach(function (x) { totE[x.entity_id] = {}; });
    PILLARS.forEach(function (p) { totP[p] = {}; });
    IND.forEach(function (i) {
      MAIN_ENT.forEach(function (x) {
        var s = covOf(i.indicator_id, x.entity_id, y) || 'sem estado';
        if (!pl || i.pillar === pl) totE[x.entity_id][s] = (totE[x.entity_id][s] || 0) + 1;
        if (totP[i.pillar]) totP[i.pillar][s] = (totP[i.pillar][s] || 0) + 1;
      });
    });
    function totTable(title, keys, nameFn, tot) {
      var t = '<div class="tot"><h3>' + e(title) + '</h3><table class="tb"><thead><tr><th></th>' + COV_ORDER.map(function (s) { return '<th class="num">' + e(COV[s][0]) + ' ' + e(COV[s][1]) + '</th>'; }).join('') +
        '<th class="num">Células</th></tr></thead><tbody>';
      keys.forEach(function (k) {
        var n = 0; Object.keys(tot[k]).forEach(function (s) { n += tot[k][s]; });
        t += '<tr class="' + (k === FOCAL ? 'focal' : '') + '"><th class="emp">' + e(nameFn(k)) + '</th>' + COV_ORDER.map(function (s) {
          var v = tot[k][s] || 0; return '<td class="num">' + v + ' <span class="ref">(' + (n ? Math.round(v / n * 100) : 0) + '%)</span></td>';
        }).join('') + '<td class="num">' + n + '</td></tr>';
      });
      return t + '</tbody></table></div>';
    }
    h += '<section class="bloco"><h2>Totais ' + miniStamp() + '</h2><div class="tots">' +
      totTable('Por empresa' + (pl ? ' — pilar ' + pl : ' — todos os pilares'), MAIN_ENT.map(function (x) { return x.entity_id; }), entName, totE) +
      totTable('Por pilar — seis empresas', PILLARS, function (p) { return PILLAR_NAME[p]; }, totP) + '</div></section>';
    var rows = inds.filter(function (i) {
      return !fs || MAIN_ENT.some(function (x) { return covOf(i.indicator_id, x.entity_id, y) === fs; });
    });
    h += '<section class="bloco"><h2>Indicadores × empresas: ' + rows.length + ' linha(s) ' + miniStamp() + '</h2>';
    h += incTable('<tr><th>ID</th><th class="col-ind">Indicador</th>' + MAIN_ENT.map(entHead).join('') + '</tr>', rows, function (i) {
      var r = '<tr><td class="id">' + e(i.indicator_id) + '</td><td class="col-ind">' + e(i.name) + '<br><span class="ref">' + e(i.pillar) + ' · ' + e(i.theme) + '</span></td>';
      MAIN_ENT.forEach(function (x) {
        r += '<td class="' + (x.entity_id === FOCAL ? 'focal' : '') + '"><button type="button" class="cel" data-ev="' + e(evKey(i.indicator_id, x.entity_id, y)) + '">' +
          covBadge(covOf(i.indicator_id, x.entity_id, y)) + '</button></td>';
      });
      return r + '</tr>';
    }, { chunk: 50, tcls: 'matriz' });
    return h + '</section>';
  }

  /* ------------------------------------------------------------------ 5. evolução */
  function restated(c) {
    return splitList(c && c.version_ids, ',').some(function (v) { return EVIDX[v] && EVIDX[v].version_reason === 'restatement'; });
  }
  function seriesFor(ind, ent) {
    var pts = [], prev = null;
    YEARS.forEach(function (y) {
      var v = view(ind, ent, y);
      if ((v.kind === 'value' || v.kind === 'published') && v.c.value_normalized !== null && v.c.value_normalized !== undefined) {
        var sig = [v.c.perimeter, v.c.basis, v.c.unit_normalized].join('|');
        pts.push({ year: y, value: Number(v.c.value_normalized), key: evKey(ind, ent, y), hollow: v.kind === 'published', brk: prev !== null && prev !== sig,
          flag: !!v.c.comparability_flags, rest: restated(v.c), unit: unitOf(v.c) });
        prev = sig;
      }
    });
    return pts;
  }
  function renderEvolucao(q) {
    var ind = param(q, 'ind', 'G03'), emp = param(q, 'empresa', '');
    if (!IND_BY[ind] && !PROXY_BY[ind]) ind = IND.length ? IND[0].indicator_id : ind;
    var h = '<div class="painel-h"><h1>Evolução temporal — ' + e(ind) + ' ' + e(indName(ind)) + '</h1>' + stamp() + '</div>';
    if (!Array.isArray(D.cells)) return h + missingBox('cells');
    var groups = PILLARS.map(function (p) {
      return { group: PILLAR_NAME[p], items: IND.filter(function (i) { return i.pillar === p; }).map(function (i) { return [i.indicator_id, i.indicator_id + ' — ' + cut(i.name, 60)]; }) };
    });
    if (arr(D.proxies).length) groups.push({ group: 'Proxies (fora da nota)', items: arr(D.proxies).map(function (p) { return [p.proxy_id, p.proxy_id + ' — proxy de ' + p.original_indicator]; }) });
    h += '<div class="filtros">' + sel('ind', ind, groups, 'Indicador') + entSel(emp, 'empresa', 'Empresa', 'Comparar todas') +
      '<span class="nota-f">Só exercícios encerrados (' + YEARS[0] + '–' + YEARS[YEARS.length - 1] + '). Anos sem valor não são ligados nem viram zero.</span></div>';
    var ents = emp && ENT_BY[emp] ? [ENT_BY[emp]] : ENT, series = [], unit = '';
    ents.forEach(function (x) {
      var pts = seriesFor(ind, x.entity_id);
      if (pts.length) { unit = unit || pts[0].unit; series.push({ id: x.entity_id, name: x.display_name, pts: pts, ci: ENT.indexOf(x), focal: x.entity_id === FOCAL }); }
    });
    var isPx = !!PROXY_BY[ind];
    h += '<section class="bloco"><h2>' + (isPx ? '<span class="pub pub-proxy_not_scored"><b>PX</b> proxy — fora da nota</span> ' : '') + 'Série ' + YEARS[0] + '–' + YEARS[YEARS.length - 1] + ' ' + miniStamp() + '</h2>';
    if (series.length) {
      h += lineChart(series, YEARS, { unit: unit, aria: 'Evolução de ' + ind });
      h += '<div class="legenda"><span class="leg-t">Leitura:</span> marcador cheio = valor harmonizado · marcador vazado = observação publicada não harmonizada · ' +
        '<b>≠</b> e linha tracejada = quebra de série (perímetro, base ou unidade diferente do ano anterior com valor) · <b>R</b> = valor reapresentado' +
        (Object.keys(EVIDX).length ? '' : ' (indisponível: evidence_index não anexado)') + ' · <b>⚑</b> = com marcas de comparabilidade. Clique no ponto para a evidência.</div>';
    } else {
      h += '<div class="faltando">Não há valor numérico para plotar neste recorte. A tabela abaixo mostra o que existe em cada exercício (categorias, textos ou a categoria de ausência).</div>';
    }
    h += '<div class="rolagem auto"><table class="tb matriz"><thead><tr><th>Empresa</th>' + YEARS.map(function (y) { return '<th>' + y + '</th>'; }).join('') + '</tr></thead><tbody>';
    ents.forEach(function (x) {
      h += '<tr class="' + (x.entity_id === FOCAL ? 'focal' : '') + '"><th class="emp">' + e(x.display_name) + (isMainEnt(x.entity_id) ? '' : '<br><span class="ref">ref. complementar</span>') + '</th>';
      var pts = {}; seriesFor(ind, x.entity_id).forEach(function (p) { pts[p.year] = p; });
      YEARS.forEach(function (y) {
        var p = pts[y], v = view(ind, x.entity_id, y), c = v.c || {};
        h += '<td>' + cellHtml(ind, x.entity_id, y) + (p && (p.brk || p.rest || p.flag) ? '<div class="mk-l">' + (p.brk ? '<span class="mk mk-brk">≠ quebra de série</span>' : '') +
          (p.rest ? '<span class="mk mk-brk">R reapresentado</span>' : '') + (p.flag ? '<span class="mk mk-flag">⚑ marcas</span>' : '') + '</div>' : '') +
          (c.publication_state === 'ranked' && c.score !== null && c.score !== undefined ? '<div class="ref">posição ' + e(c.position) + 'º · nota ' + e(fmt(c.score)) + '</div>' : '') + '</td>';
      });
      h += '</tr>';
    });
    return h + '</tbody></table></div></section>';
  }

  /* ------------------------------------------------------------------ 6. DDQ */
  function ddqReason(d) {
    var f = splitList(d.flags, '|');
    var why = f.filter(function (x) { return /não comparável/i.test(x); });
    return (why.length ? why : f).join(' · ');
  }
  function comp(v, state) {
    if (v !== null && v !== undefined) return '<span class="v">' + e(fmt(v)) + '</span>';
    return '<span class="abs abs-unk" title="componente não avaliado; ver marcas"><b>—</b> ' + e(state === 'not_assessed' || !state ? 'não avaliado' : state) + '</span>';
  }
  function ddqTable(pairs, withYear) {
    var h = '<div class="rolagem auto"><table class="tb ddq"><thead><tr><th>Empresa</th>' + (withYear ? '<th>Exercício</th>' : '') +
      '<th class="num" title="Rastreabilidade">R rastreabilidade</th><th class="num" title="Cobertura dos indicadores prioritários">C cobertura</th><th class="num" title="Asseguração externa">A asseguração</th>' +
      '<th class="num" title="Tempestividade">T tempestividade</th><th>K consistência</th><th>DDQ agregado</th><th>Cobertura prioritária por pilar</th><th>Classes de evidência</th><th class="col-ind">Marcas e motivo</th></tr></thead><tbody>';
    pairs.forEach(function (pr) {
      var d = IDX.ddq.get(pr[0] + '|' + pr[1]);
      h += '<tr class="' + (pr[0] === FOCAL ? 'focal' : '') + '"><th class="emp">' + e(entName(pr[0])) + '</th>' + (withYear ? '<td>' + e(pr[1]) + '</td>' : '');
      if (!d) { h += '<td colspan="9"><span class="abs abs-unk"><b>?</b> sem linha de DDQ nos dados para este exercício</span></td></tr>'; return; }
      var agg = (DDQ_NO_AGG || d.ddq_state === 'components_only_not_compared')
        ? '<span class="abs abs-unk" title="V-6: profundidade de coleta desigual entre empresas"><b>—</b> sem nota agregada</span> <span class="ref">só componentes, sem comparação entre empresas</span>'
        : d.ddq_comparable && d.ddq_score !== null && d.ddq_score !== undefined
        ? '<span class="v">' + e(fmt(d.ddq_score)) + '</span> <span class="ref">só componentes comuns: ' + e(d.ddq_common_components) + ' · sem ranking</span>'
        : '<span class="abs abs-not_comparable"><b>≠</b> não comparável</span> <span class="ref">sem nota agregada</span>';
      h += '<td class="num">' + comp(d.R_traceability) + '</td><td class="num">' + comp(d.C_coverage) + '</td><td class="num">' + comp(d.A_assurance) + '</td><td class="num">' + comp(d.T_timeliness) +
        '</td><td>' + (d.K_state === 'not_assessed' ? '<span class="abs abs-unk"><b>—</b> não avaliado</span>' : e(d.K_state)) + '</td><td>' + agg + '</td><td>' + e(d.coverage_priority_by_pillar || '—') +
        '</td><td>' + e(d.evidence_class_distribution || '—') + '</td><td class="col-ind motivo">' + e(ddqReason(d) || '—') + '</td></tr>';
    });
    return h + '</tbody></table></div>';
  }
  function renderDdq(q) {
    var ya = param(q, 'ano', String(LAST_YEAR)), all = ya === 'todos', y = all ? null : yearParam(q);
    var h = '<div class="painel-h"><h1>Disclosure &amp; Data Quality — ' + (all ? 'todos os exercícios' : 'exercício ' + y) + '</h1>' + stamp() + '</div>';
    if (!Array.isArray(D.ddq)) return h + missingBox('ddq');
    h += '<div class="filtros">' + sel('ano', all ? 'todos' : y, [['todos', 'Todos os exercícios']].concat(YEARS.map(function (x) { return [x, 'Exercício ' + x]; })), 'Exercício') + '</div>';
    h += '<div class="alerta"><b>DDQ não é desempenho</b> e nunca multiplica nem entra em nota. Componentes de 0 a 100: R rastreabilidade (sem o fator de verificação do SEIB), C cobertura dos indicadores prioritários, ' +
      'A asseguração, T tempestividade, K consistência. A nota agregada só usa os componentes disponíveis para <b>todas</b> as empresas do grupo; quando há menos de dois em comum, o DDQ fica ' +
      '<b>não comparável</b> e os componentes são exibidos sem agregado. Não há ranking de DDQ entre empresas (achado R-8 da reauditoria).' +
      (DDQ_NO_AGG ? ' <b>v0.4 (V-6): não há nota agregada de DDQ</b> — a profundidade de coleta do SEIB difere entre empresas; exibem-se só os componentes. Sem DDQ no grupo B3.' : '') + '</div>';
    var pairs = [];
    ENT.forEach(function (x) { (all ? YEARS : [y]).forEach(function (yy) { pairs.push([x.entity_id, yy]); }); });
    h += '<section class="bloco"><h2>Componentes por empresa' + (all ? ' e exercício' : '') + ' ' + miniStamp() + '</h2>' + ddqTable(pairs, all) + '</section>';
    return h;
  }

  /* ------------------------------------------------------------------ 7. controvérsias */
  function evstBadge(s) { return '<span class="evst evst-' + e(s) + '"><b>' + ({ allegation: 'A', investigation: 'I', decision: 'D', confirmed: 'F' }[s] || '?') + '</b> ' + e(lab(EVST, s)) + '</span>'; }
  function renderControversias(q) {
    var C = obj(D.controversies), emp = param(q, 'empresa', ''), tp = param(q, 'tipo', ''), st = param(q, 'status', ''), txt = param(q, 'busca', '');
    var h = '<div class="painel-h"><h1>Controvérsias</h1>' + stamp() + '</div>';
    h += '<div class="alerta fixo"><b>Contagem NÃO comparável entre empresas.</b>' + (C.comparability ? ' Aviso que vem nos dados: “' + e(C.comparability) + '”.' : '') +
      ' O número de eventos depende de quanto cada empresa foi pesquisada e de quanto ela mesma divulga (viés de cobertura): mais eventos registrados não significa pior conduta. ' +
      'Controvérsias não entram em nenhuma nota. Alegação e investigação não são fato confirmado.</div>';
    if (!Array.isArray(C.events)) return h + missingBox('controversies.events');
    arr(C.warnings).forEach(function (w) { h += '<div class="alerta">' + e(typeof w === 'string' ? w : JSON.stringify(w)) + '</div>'; });
    var ids = uniq(C.events.map(function (x) { return x.entity_id; }));
    h += '<div class="filtros">' + sel('empresa', emp, [['', 'Todas as empresas']].concat(ids.map(function (i) { return [i, entName(i)]; })), 'Empresa') +
      sel('tipo', tp, [['', 'Todos os tipos']].concat(uniq(C.events.map(function (x) { return x.event_type; })).map(function (t) { return [t, lab(EVTYPE, t)]; })), 'Tipo') +
      sel('status', st, [['', 'Todo status de evidência']].concat(EVST_ORDER.map(function (s) { return [s, EVST[s]]; })), 'Status de evidência') +
      search('busca', txt, 'texto do resumo') + '</div>';
    var needle = txt.toLowerCase();
    var rows = C.events.filter(function (x) {
      return (!emp || x.entity_id === emp) && (!tp || x.event_type === tp) && (!st || x.evidence_status === st) &&
        (!needle || ((x.summary_pt || '') + ' ' + (x.legal_status || '') + ' ' + (x.legal_entity_or_unit || '')).toLowerCase().indexOf(needle) >= 0);
    }).sort(function (a, b) { return String(b.occurred_on || b.published_on || '').localeCompare(String(a.occurred_on || a.published_on || '')); });
    h += '<section class="bloco"><h2>' + rows.length + ' de ' + C.events.length + ' evento(s) registrado(s) ' + miniStamp() + '</h2>';
    h += incTable('<tr><th>Data</th><th>Empresa</th><th>Tipo</th><th>Status de evidência</th><th class="col-res">Resumo</th><th class="col-ind">Situação e resposta</th><th class="col-ind">Fontes</th></tr>', rows, function (x) {
      var src = arr(x.sources).map(function (s) {
        return '<div class="fonte"><b>' + e(s.publisher || 'fonte sem emissor informado') + '</b>' + (s.published_on ? ' · ' + e(s.published_on) : '') + '<br>' + e(s.title || '') +
          '<br><span class="url" title="Endereço exibido como texto: o dashboard não abre links nem acessa a rede.">' + e(s.url || '') + '</span></div>';
      }).join('') || '<span class="abs abs-unk"><b>?</b> sem fonte nos dados</span>';
      return '<tr class="' + (x.entity_id === FOCAL ? 'focal' : '') + '"><td class="nw">' + e(x.occurred_on || '—') + (x.published_on ? '<br><span class="ref">publicado ' + e(x.published_on) + '</span>' : '') +
        '<br><span class="ref">' + e(x.event_id) + '</span></td><td>' + e(entName(x.entity_id)) + '<br><span class="ref">' + e(x.legal_entity_or_unit || '') + ' · ' + e(x.country || '') + '</span></td><td>' +
        e(lab(EVTYPE, x.event_type)) + (arr(x.related_indicators).length ? '<br><span class="ref">indicadores: ' + e(arr(x.related_indicators).join(', ')) + '</span>' : '') + '</td><td>' + evstBadge(x.evidence_status) +
        '</td><td class="col-res">' + e(x.summary_pt || '') + '</td><td class="col-ind">' + e(x.legal_status || '—') + '<br><span class="ref">alcance: ' + e(x.scope || '—') + ' · resolução: ' + e(x.resolution_status || '—') +
        (x.financial_exposure ? ' · exposição: ' + e(typeof x.financial_exposure === 'string' ? x.financial_exposure : JSON.stringify(x.financial_exposure)) : '') + '</span>' +
        (x.company_response ? '<br><span class="ref">resposta da empresa: ' + e(x.company_response) + '</span>' : '') + '</td><td class="col-ind">' + src + '</td></tr>';
    }, { chunk: 25, tcls: 'contr' });
    return h + '</section>';
  }

  /* ------------------------------------------------------------------ 8. evidências */
  function rowValue(c) {
    if (c.absence_category) return absBadge(c.absence_category) + (c.value_raw ? '<span class="tag-nh">há valor publicado</span>' : '');
    if (hasVal(c)) return '<span class="v' + (c.is_harmonized ? '' : ' nh') + '">' + e(cut(valText(c), 40)) + '</span> <span class="u">' + e(unitOf(c)) + '</span>' +
      (c.is_harmonized ? '' : '<span class="tag-nh">não harmonizado</span>');
    if (c.value_raw) return '<span class="txt">texto publicado</span>';
    return '<span class="abs abs-unk"><b>?</b> sem valor e sem categoria</span>';
  }
  function renderEvidencias(q) {
    var emp = param(q, 'empresa', FOCAL), ya = param(q, 'ano', String(LAST_YEAR)), all = ya === 'todos', y = all ? null : yearParam(q),
      pl = param(q, 'pilar', ''), nat = param(q, 'natureza', ''), ver = param(q, 'verif', ''), txt = param(q, 'busca', ''), so = param(q, 'comvalor', '1') === '1';
    if (!ENT_BY[emp]) emp = ENT.length ? ENT[0].entity_id : emp;
    var h = '<div class="painel-h"><h1>Evidências e fontes — ' + e(entName(emp)) + ', ' + (all ? 'todos os exercícios' : 'exercício ' + y) + '</h1>' + stamp() + '</div>';
    if (!Array.isArray(D.cells)) return h + missingBox('cells');
    h += '<div class="filtros">' + entSel(emp) + sel('ano', all ? 'todos' : y, [['todos', 'Todos os exercícios']].concat(YEARS.map(function (x) { return [x, 'Exercício ' + x]; })), 'Exercício') +
      pillarSel(pl, true) + sel('natureza', nat, [['', 'Toda natureza'], ['reported', 'reportado'], ['ai_extracted', 'extraído por IA'], ['calculated', 'calculado'], ['estimated', 'estimado']], 'Natureza') +
      sel('verif', ver, [['', 'Qualquer verificação'], ['confirmed', 'confirmado'], ['unverified', 'não verificado']], 'Verificação') +
      search('busca', txt, 'ID, documento ou trecho') + check('comvalor', so, 'só linhas com observação') + '</div>';
    var ys = all ? YEARS : [y];

    h += '<section class="bloco"><h2>De onde vem cada nota ' + miniStamp() + '</h2><div class="chips">';
    ys.forEach(function (yy) {
      PILLARS.forEach(function (p) {
        var r = IDX.pillar.get(emp + '|' + yy + '|' + p);
        if (!r) return;
        var ok = r.state === 'scored' && r.score !== null && r.score !== undefined && Number(r.weighted_coverage) >= MIN_COV;
        h += '<span class="chip"><b>' + (all ? yy + ' · ' : '') + 'Pilar ' + p + '</b> ' + (ok ? '✔ nota ' + e(fmt(r.score)) : '⊘ ' + e(lab(PILLAR_STATE, r.state)) + ' — sem nota') +
          ' · ' + e(r.reason || ('cobertura ' + pct(r.weighted_coverage))) + '</span>';
      });
    });
    h += '</div>';
    var notas = [];
    ys.forEach(function (yy) {
      scoredIndicators(pl).forEach(function (i) {
        var c = primary(cellsOf(i.indicator_id, emp, yy));
        if (c && c.publication_state === 'ranked' && c.score !== null && c.score !== undefined) notas.push({ i: i, y: yy, c: c });
      });
    });
    if (notas.length) {
      h += '<table class="tb"><thead><tr><th>Exercício</th><th>Indicador</th><th>Valor usado</th><th class="num">Posição</th><th class="num">Nota</th><th>Natureza e verificação</th><th>Documento</th><th>Pág.</th><th></th></tr></thead><tbody>';
      notas.forEach(function (n) {
        h += '<tr><td>' + n.y + '</td><td><b>' + e(n.i.indicator_id) + '</b> ' + e(n.i.name) + '</td><td>' + rowValue(n.c) + '</td><td class="num">' + e(n.c.position) + 'º de ' + e(n.c.n_peers) +
          '</td><td class="num"><b>' + e(fmt(n.c.score)) + '</b></td><td>' + marks(n.c) + ' ' + e(lab(NATURE, n.c.nature)) + ' · ' + e(lab(VERIF, n.c.verification_status)) + '</td><td>' + e(cut(n.c.document_title, 70)) +
          '</td><td>' + e(n.c.page || '—') + '</td><td><button type="button" class="btn" data-ev="' + e(evKey(n.i.indicator_id, emp, n.y)) + '">auditar</button></td></tr>';
      });
      h += '</tbody></table>';
    } else {
      h += '<p class="expl">O motor não atribuiu nota de indicador a ' + e(entName(emp)) + ' neste recorte' + (pl ? ' (pilar ' + pl + ')' : '') + '. Nenhuma nota é exibida.</p>';
    }
    h += '</section>';

    var needle = txt.toLowerCase(), rows = [];
    arr(D.cells).forEach(function (c) {
      if (c.entity_id !== emp) return;
      if (!all && c.fiscal_year !== y) return;
      if (pl && c.pillar !== pl) return;
      if (so && !c.value_raw && !hasVal(c)) return;
      if (nat && c.nature !== nat) return;
      if (ver && c.verification_status !== ver) return;
      if (needle && (c.indicator_id + ' ' + (c.document_title || '') + ' ' + (c.evidence_excerpt || '') + ' ' + indName(c.indicator_id)).toLowerCase().indexOf(needle) < 0) return;
      rows.push(c);
    });
    h += '<section class="bloco"><h2>Observações e evidências: ' + rows.length + ' linha(s) ' + miniStamp() + '</h2>' +
      '<p class="expl">Uma linha por valor harmonizado ou por observação publicada. "Extraído por IA" não é dado verificado. Clique em <b>auditar</b> para o painel completo.</p>';
    h += incTable('<tr><th>Ano</th><th>ID</th><th class="col-ind">Indicador</th><th>Valor</th><th>Publicação</th><th>Natureza</th><th>Verificação</th><th class="col-ind">Documento</th><th>Pág.</th><th class="col-ind">Trecho de evidência</th><th></th></tr>', rows, function (c) {
      return '<tr><td>' + e(c.fiscal_year) + '</td><td class="id">' + e(c.indicator_id) + '</td><td class="col-ind">' + e(cut(indName(c.indicator_id), 60)) + '</td><td>' + rowValue(c) + '</td><td>' +
        pubBadge(c.publication_state) + (c.publication_state === 'ranked' && c.score !== null && c.score !== undefined ? '<br><span class="ref">posição ' + e(c.position) + 'º · nota ' + e(fmt(c.score)) + '</span>' : '') +
        '</td><td>' + (c.nature ? marks({ nature: c.nature }) + ' ' + e(lab(NATURE, c.nature)) : '—') + '</td><td>' + (c.verification_status ? e(lab(VERIF, c.verification_status)) : '—') +
        '</td><td class="col-ind">' + e(cut(c.document_title, 90) || '—') + '</td><td>' + e(cut(c.page, 18) || '—') + '</td><td class="col-ind trecho">' + e(cut(c.evidence_excerpt, 140) || '—') +
        '</td><td><button type="button" class="btn" data-ev="' + e(evKey(c.indicator_id, c.entity_id, c.fiscal_year)) + '">auditar</button></td></tr>';
    }, { chunk: 60, tcls: 'evid' });
    h += '</section>' + provBlock();
    return h;
  }
  function provBlock() {
    var rows = [['Rótulo', D.label], ['Escopo', D.scope], ['Schema dos dados', D.schema_version], ['Gerado em (UTC)', D.generated_at], ['Motor', 'seib.scoring@' + (P.engine_version || '?')],
      ['Configuração', (P.config_version || '?') + ' · sha256 ' + (P.config_sha256 || '?')], ['Matriz de indicadores', (P.matrix_version || P.roles_version || '?') + ' · sha256 ' + (P.matrix_sha256 || P.roles_sha256 || '?')],
      ['Tabela harmonizada', (P.harmonized_version || '?') + ' · sha256 ' + (P.harmonized_sha256 || '?')], ['Proxies', (P.proxies_version || '?') + ' · sha256 ' + (P.proxies_sha256 || '?')],
      ['Origem dos papéis', P.roles_source], ['Tabelas auxiliares anexadas', arr(EX.files).join(', ') || 'nenhuma']];
    return '<section class="bloco"><h2>Versão do modelo e proveniência da execução</h2><table class="tb kv"><tbody>' + rows.map(function (r) {
      return '<tr><th>' + e(r[0]) + '</th><td class="mono">' + e(r[1] === null || r[1] === undefined ? 'não informado nos dados' : r[1]) + '</td></tr>';
    }).join('') + '</tbody></table></section>';
  }

  /* ------------------------------------------------------------------ painel de auditoria (gaveta) */
  function kv(label, value, cls) {
    var empty = value === null || value === undefined || value === '';
    return '<tr><th>' + e(label) + '</th><td class="' + (cls || '') + (empty ? ' vazio' : '') + '">' + (empty ? 'não consta nos dados' : value) + '</td></tr>';
  }
  function obsBlock(c, n, total, open) {
    var h = '<details class="obs"' + (open ? ' open' : '') + '><summary><b>Observação ' + n + ' de ' + total + '</b> — ' + (c.is_harmonized ? 'linha da tabela harmonizada (' + e(c.harmonized_status) + ')' : 'observação publicada, não harmonizada') +
      ' · ' + rowValue(c) + '</summary><table class="tb kv"><tbody>';
    h += kv('Valor original como publicado', c.value_raw ? '<span class="mono">' + e(c.value_raw) + '</span>' : null);
    h += kv('Unidade, escala e moeda reportadas', [c.unit_reported, c.scale_reported, c.currency_reported].filter(Boolean).map(e).join(' · '));
    h += kv('Valor normalizado ou derivado', hasVal(c) ? '<b>' + e(valText(c)) + '</b> ' + e(c.unit_normalized || '') +
      (c.value_normalized !== null && c.value_normalized !== undefined ? ' <span class="ref">(valor exato: ' + e(c.value_normalized) + ')</span>' : '') : null);
    h += kv('Transformação', c.derivation ? e(c.derivation) + (c.derivation_formula ? ' — fórmula: <span class="mono">' + e(c.derivation_formula) + '</span>' : '') : null);
    var di = null;
    try { di = c.derivation_inputs ? JSON.parse(c.derivation_inputs) : null; } catch (err) { di = null; }
    if (di && typeof di === 'object') {
      h += kv('Insumos da transformação', '<table class="tb mini"><thead><tr><th>version_id</th><th>Papel</th><th class="num">Valor normalizado</th><th>Unidade</th></tr></thead><tbody>' +
        Object.keys(di).map(function (k) {
          var x = di[k] || {};
          return '<tr><td class="mono">' + e(k) + '</td><td>' + e({ numerator: 'numerador', denominator: 'denominador' }[x.role] || x.role || '—') + '</td><td class="num">' + e(x.value_normalized) + '</td><td>' + e(x.unit || '') + '</td></tr>';
        }).join('') + '</tbody></table>');
    } else if (c.derivation_inputs) h += kv('Insumos da transformação', '<span class="mono">' + e(c.derivation_inputs) + '</span>');
    h += kv('Natureza', c.nature ? marks({ nature: c.nature }) + ' ' + e(lab(NATURE, c.nature)) + (c.input_natures ? ' · insumos: ' + e(splitList(c.input_natures, ',').map(function (x) { return lab(NATURE, x); }).join(', ')) : '') +
      (c.nature === 'ai_extracted' || /ai_extracted/.test(c.input_natures || '') ? ' <span class="aviso-ia">extração por IA não é dado verificado</span>' : '') : null);
    h += kv('Verificação (pior dos insumos)', c.verification_status ? e(lab(VERIF, c.verification_status)) : null);
    h += kv('Classe de evidência', e(c.evidence_class));
    h += kv('Perímetro', e(c.perimeter));
    h += kv('Base', e(c.basis)) + kv('Base de medição', e(c.measurement_basis)) + kv('Data-base (fim do período)', e(c.period_end));
    h += kv('Marcas de comparabilidade', splitList(c.comparability_flags, '|').length ? '<ul class="flags">' + splitList(c.comparability_flags, '|').map(function (f) { return '<li>' + e(f) + '</li>'; }).join('') + '</ul>' : null);
    h += kv('Fonte (registro)', e(c.source_id));
    h += kv('Documento', e(c.document_title));
    h += kv('Página', c.page ? '<b>' + e(c.page) + '</b>' : null);
    h += kv('Seção ou tabela', e(c.section_or_table));
    h += kv('Trecho de evidência', c.evidence_excerpt ? '<q class="trecho">' + e(c.evidence_excerpt) + '</q>' : null);
    h += kv('document_id', c.document_id ? '<span class="mono">' + e(c.document_id) + '</span>' : null);
    h += kv('version_id (Silver)', c.version_ids ? '<span class="mono">' + splitList(c.version_ids, ',').map(e).join('<br>') + '</span>' : null);
    h += kv('Id da derivação (Gold)', c.derived_id ? '<span class="mono">' + e(c.derived_id) + '</span>' : null);
    h += '</tbody></table>';
    var vids = uniq(splitList(c.version_ids, ','));
    if (vids.length) {
      if (Object.keys(EVIDX).length) {
        h += '<h4>Evidência por insumo (evidence_index)</h4>';
        vids.forEach(function (v) {
          var x = EVIDX[v];
          if (!x) { h += '<div class="faltando">version_id ' + e(v) + ' não está no evidence_index anexado.</div>'; return; }
          h += '<table class="tb kv insumo"><tbody>' + kv('version_id', '<span class="mono">' + e(v) + '</span>') +
            kv('Indicador e ano do insumo', e(x.indicator_id) + ' · ' + e(x.fiscal_year)) +
            kv('Documento', e(x.document_title)) + kv('Tipo de documento', e(x.doc_type)) + kv('Emissor / fonte (registro)', e(x.source_id)) +
            kv('Origem do arquivo', x.origin_url ? '<span class="url">' + e(x.origin_url) + '</span>' : null) +
            kv('Data de publicação do documento', e(x.document_published_at)) +
            kv('Página', x.page ? '<b>' + e(x.page) + '</b>' : null) + kv('Seção', e(x.section)) + kv('Tabela', e(x.table_ref)) +
            kv('Trecho', x.text_excerpt ? '<q class="trecho">' + e(x.text_excerpt) + '</q>' : null) +
            kv('Natureza', x.nature ? e(lab(NATURE, x.nature)) : null) + kv('Método de extração e coletor', [x.extraction_method, x.collector].filter(Boolean).map(e).join(' · ')) +
            kv('Coletado em / gravado em', [x.collected_at, x.recorded_at].filter(Boolean).map(e).join(' / ')) +
            kv('Motivo da versão', x.version_reason ? (x.version_reason === 'restatement' ? '<b class="reap">reapresentação (restatement)</b>' : e(x.version_reason)) : null) +
            kv('Verificação: resultado', x.verification_outcome ? e(lab(VERIF, x.verification_outcome)) : e(lab(VERIF, x.verification_status)) + ' (nenhum evento de verificação)') +
            kv('Verificação: método, verificador e data', [x.verification_method, x.verifier, x.verified_at].filter(Boolean).map(e).join(' · ')) +
            kv('Nível de restrição', e(x.restriction_level)) + kv('Notas', e(x.notes)) + '</tbody></table>';
        });
      } else {
        h += '<div class="faltando">Detalhe por <code>version_id</code> (tipo de documento, verificador, datas) indisponível: <code>evidence_index.csv</code> não foi anexado na construção.</div>';
      }
    }
    return h + '</details>';
  }
  function evidenceHtml(key) {
    var k = key.split('~'), ind = k[0], ent = k[1], year = Number(k[2]), grp = k[3] || '';
    var rows = cellsOf(ind, ent, year, grp), p = primary(rows), I = IND_BY[ind], PX = PROXY_BY[ind];
    var periodo = grp === 'b3' ? (p && p.period_label ? p.period_label : 'grupo B3, ano ' + year) : 'exercício ' + year;
    var h = '<header class="gv-h"><div><h2>' + e(ind) + ' — ' + e(I ? I.name : indName(ind)) + '</h2><div class="gv-sub"><b>' + e(entName(ent)) + '</b> · ' + e(periodo) +
      (grp === 'b3' ? ' · <b>grupo B3 (separado das academias)</b>' : '') + '</div></div><button type="button" class="btn fechar" data-close="1" aria-label="Fechar painel de evidência">Fechar ✕</button></header>' + stamp();

    h += '<section><h3>Indicador</h3><table class="tb kv"><tbody>';
    if (PX) {
      h += kv('ID', '<b>' + e(ind) + '</b> <span class="pub pub-proxy_not_scored"><b>PX</b> proxy — fora da nota</span>') + kv('Indicador original', e(PX.original_indicator) + ' — ' + e(indName(PX.original_indicator))) +
        kv('Definição do proxy', e(PX.definition)) + kv('Por que não é o original', e(PX.why_not_original)) + kv('Unidade', e(PX.unit));
    } else if (I) {
      h += kv('ID', '<b>' + e(ind) + '</b>') + kv('Nome', e(I.name)) + kv('Definição', e(I.definition)) + kv('Pilar e tema', e(I.pillar) + ' · ' + e(I.theme)) +
        kv('Classe e elegibilidade', e(lab(CLASSE, I['class'])) + ' · ' + e(lab(ELIG, I.scoring_eligibility))) + kv('Direção', e(lab(DIRECTION, I.comparison_type))) +
        kv('Fórmula de normalização', e(I.normalization_form) + (I.transform ? ' · transformação ' + e(I.transform) : '')) +
        kv('Unidade-alvo', e(I.target_unit)) + kv('Unidade do dicionário', e(I.dictionary_unit)) +
        kv('Grupo de sobreposição', I.overlap_group ? e(I.overlap_group) + (I.preferred_in_group ? ' (preferido do grupo)' : ' (não preferido)') : null) +
        kv('Proxies vinculados', arr(I.proxies).length ? e(I.proxies.join(', ')) + ' (exibidos à parte, fora da nota)' : null);
    } else h += kv('ID', e(ind)) + kv('Metadados', null);
    h += '</tbody></table></section>';

    h += '<section><h3>Resultado no motor</h3>';
    if (!p) h += '<div class="faltando">Não há linha para esta célula em <code>' + (grp === 'b3' ? 'b3.cells' : 'cells') + '</code>. Nada é presumido: sem valor, sem nota.</div>';
    else {
      h += '<table class="tb kv"><tbody>' + kv('Estado de publicação', pubBadgeI(p.indicator_id, p.publication_state)) +
        kv('Pares comparáveis', p.n_peers === null || p.n_peers === undefined ? null : e(p.n_peers));
      if (p.publication_state === 'ranked' && p.score !== null && p.score !== undefined) {
        h += kv('Posição', '<b>' + e(p.position) + 'º</b> de ' + e(p.n_peers)) + kv('Nota (0–100)', '<b>' + e(fmt(p.score)) + '</b> <span class="ref">percentil por posto médio; preliminar</span>');
      } else {
        h += kv('Posição e nota', '<span class="semnota">sem posição e sem nota</span> — ' + e(p.publication_state === 'descriptive' ? (isForced(p.indicator_id) ? FORCED_LABEL : 'comparação descritiva (3 pares)') :
          p.publication_state === 'data_only' ? 'só dados (pares insuficientes ou todos empatados)' : p.publication_state === 'ranked' ? 'esta empresa não tem valor elegível no ranking' : 'indicador fora da nota'));
      }
      if (p.publication_state === 'descriptive') h += kv('Mediana dos pares', p.peer_median === null || p.peer_median === undefined ? null : e(fmt(p.peer_median))) +
        kv('Distância à mediana', p.distance_to_median === null || p.distance_to_median === undefined ? null : e(fmt(p.distance_to_median)));
      h += kv('Estado interno do indicador', e(p.indicator_status));
      if (p.absence_category) h += kv('Categoria de ausência', absBadge(p.absence_category) + ' <span class="ref">' + e((ABS[p.absence_category] || [])[2] || '') + '</span>');
      if (p.exclusion_reason) h += kv('Motivo da exclusão', e(p.exclusion_reason));
      if (p.absence_note) h += kv('Nota de ausência', e(p.absence_note));
      h += '</tbody></table>';
    }
    h += '</section>';

    if (grp !== 'b3') {
      var cv = IDX.cov.get(ind + '|' + ent + '|' + year), cs = cv ? cv.coverage_status : (p ? p.coverage_status : null);
      h += '<section><h3>Cobertura (independente do desempenho)</h3><table class="tb kv"><tbody>' + kv('Estado', cs ? covBadge(cs) : (PX ? 'proxies não têm estado de cobertura' : null));
      if (cv) h += kv('Base do estado', e(cv.status_basis)) + kv('Observações', e(cv.n_observations)) + kv('Localização da evidência', e(cv.evidence_location)) + kv('Justificativa', e(cv.rationale)) +
        kv('Lacuna', e(cv.gap)) + kv('Alertas de comparabilidade', e(cv.comparability_alerts));
      h += '</tbody></table></section>';
    }

    var withData = rows.filter(function (c) { return c.value_raw || hasVal(c) || c.version_ids; });
    h += '<section><h3>Observações usadas e evidência (' + withData.length + ')</h3>';
    if (!withData.length) h += '<p class="expl">Nenhuma observação registrada para esta célula' + (p && p.absence_category ? ': ' + e(lab({}, (ABS[p.absence_category] || [])[1])) : '') + '. Ausência de divulgação não é desempenho ruim.</p>';
    withData.forEach(function (c, i) { h += obsBlock(c, i + 1, withData.length, i < 3); });
    h += '</section>' + provBlock();
    return h;
  }
  var lastFocus = null;
  function openDrawer(key) {
    drawer.innerHTML = evidenceHtml(key);
    drawer.hidden = false; drawerBg.hidden = false;
    drawer.scrollTop = 0;
    var b = drawer.querySelector('[data-close]'); if (b) b.focus();
  }
  function closeDrawer() { drawer.hidden = true; drawerBg.hidden = true; drawer.innerHTML = ''; }

  /* ------------------------------------------------------------------ 9. B3 */
  /* ------------------------------------------------------------------ comparação nacional (Smart Fit × B3)
     Pedido do usuário (2026-11-17): comparar a Smart Fit com empresas da B3, além dos pares globais.
     A tela só reorganiza valores publicados pelo motor para o grupo B3. Com filtro de subsetor, a
     posição é recontada na tela a partir desses valores (ordem simples; não é nota). Os dois grupos
     aparecem lado a lado, nunca misturados em um ranking único. */
  var B3_ENT = {};
  arr(B3.entities).concat(arr(EX.b3_entities)).forEach(function (x) { if (x && x.entity_id && !B3_ENT[x.entity_id]) B3_ENT[x.entity_id] = x; });
  var B3_IND = {};
  arr(B3.indicators).forEach(function (x) { if (x && x.indicator_id) B3_IND[x.indicator_id] = x; });
  function b3Name(id) { return id === FOCAL ? 'Smart Fit' : (B3_ENT[id] && B3_ENT[id].display_name) || entName(id); }
  function b3Sub(id) { return (B3_ENT[id] && B3_ENT[id].subsector) || null; }
  function b3Dir(ind) {
    /* X-17: indicador com metadados do grupo B3 usa SÓ a direção declarada ali (ausente ou 'none' = sem direção);
       o dicionário só vale para os indicadores pontuados pelo motor, que não trazem metadados próprios */
    var meta = B3_IND[ind];
    var d = meta ? (meta.scored === false ? meta.direction : (meta.direction || (IND_BY[ind] && IND_BY[ind].comparison_type))) : (IND_BY[ind] && IND_BY[ind].comparison_type);
    return d === 'higher_is_better' ? 1 : d === 'lower_is_better' ? -1 : 0;
  }
  function b3IndName(ind) { return (B3_IND[ind] && B3_IND[ind].name) || indName(ind); }
  function median(vals) {
    if (!vals.length) return null;
    var s = vals.slice().sort(function (a, b) { return a - b; }), m = Math.floor(s.length / 2);
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }
  /* posição = 1 + nº de empresas com valor estritamente melhor; empates dividem a posição */
  function posIn(rows, value, dir) {
    var better = 0;
    rows.forEach(function (r) { if (dir > 0 ? r.value_num > value : r.value_num < value) better++; });
    return better + 1;
  }
  function stripChart(rows, dir, unit) {
    var W = 720, H = 64, L = 14, R = 14, vals = rows.map(function (r) { return r.value_num; });
    var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
    if (hi === lo) { hi = lo + 1; }
    function X(v) { return L + (W - L - R) * (v - lo) / (hi - lo); }
    var med = median(vals), s = '<svg class="graf strip" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Distribuição dos valores no grupo B3; Smart Fit em destaque">';
    s += '<line class="g-ax" x1="' + L + '" y1="34" x2="' + (W - R) + '" y2="34"/>';
    s += '<line class="g-med" x1="' + X(med) + '" y1="14" x2="' + X(med) + '" y2="46"/><text class="g-t" x="' + X(med) + '" y="10" text-anchor="middle">mediana ' + e(fmt(med)) + '</text>';
    rows.forEach(function (r) {
      if (r.entity_id === FOCAL) return;
      s += '<circle class="g-dot" cx="' + X(r.value_num) + '" cy="34" r="4"><title>' + e(b3Name(r.entity_id) + ': ' + fmt(r.value_num) + ' ' + (unit || '')) + '</title></circle>';
    });
    rows.forEach(function (r) {
      if (r.entity_id !== FOCAL) return;
      s += '<circle class="g-dot focal" cx="' + X(r.value_num) + '" cy="34" r="7"><title>Smart Fit: ' + e(fmt(r.value_num) + ' ' + (unit || '')) + '</title></circle>' +
        '<text class="g-t focal" x="' + X(r.value_num) + '" y="60" text-anchor="middle">Smart Fit ' + e(fmt(r.value_num)) + '</text>';
    });
    s += '<text class="g-t" x="' + L + '" y="60">' + e(fmt(lo)) + '</text><text class="g-t" x="' + (W - R) + '" y="60" text-anchor="end">' + e(fmt(hi)) + '</text>';
    return s + '</svg><div class="ref">' + (dir > 0 ? 'Direita = melhor (maior é melhor).' : dir < 0 ? 'Esquerda = melhor (menor é melhor).' : 'Sem direção definida: só dados, sem posição.') + '</div>';
  }
  function renderNacional(q) {
    var h = '<div class="painel-h"><h1>Comparação nacional — Smart Fit × empresas da B3</h1>' + stamp('<b>grupo B3 separado dos pares globais</b>') + '</div>';
    if (!D.b3 || !Array.isArray(B3.indicator_scores)) return h + missingBox('b3.indicator_scores');
    var scoredInd = {};
    B3.indicator_scores.forEach(function (s) { scoredInd[s.indicator_id] = 1; });
    var extra = arr(B3.values).filter(function (v) { return !scoredInd[v.indicator_id]; });
    function isNum(s) { return s.value_num !== null && s.value_num !== undefined; }
    var scores = B3.indicator_scores.filter(isNum).concat(extra.filter(isNum));
    var texts = extra.filter(function (v) { return !isNum(v) && v.value_text; });
    var years = uniq(scores.concat(texts).map(function (s) { return s.fiscal_year; })).sort();
    var defY = years.indexOf(LAST_YEAR) >= 0 ? LAST_YEAR : years[years.length - 1];
    var y = Number(param(q, 'nano', defY));
    if (years.indexOf(y) < 0) y = defY;
    var subs = uniq(Object.keys(B3_ENT).map(function (k) { return B3_ENT[k].subsector; })).sort();
    var sub = param(q, 'nsub', 'todos');
    if (sub !== 'todos' && subs.indexOf(sub) < 0) sub = 'todos';
    function inSub(id) { return sub === 'todos' || id === FOCAL || b3Sub(id) === sub; }
    var inds = uniq(scores.filter(function (s) { return s.fiscal_year === y; }).map(function (s) { return s.indicator_id; })).sort();
    var nEnt = uniq(scores.filter(function (s) { return s.fiscal_year === y && inSub(s.entity_id); }).map(function (s) { return s.entity_id; })).length;

    h += '<div class="alerta fixo"><b>Como ler.</b> Empresas brasileiras de capital aberto de varejo, saúde, educação, lazer e serviços ao consumidor (' +
      Object.keys(B3_ENT).length + ' no cadastro), com dados estruturados do Formulário de Referência da CVM. ' + e(B3.label ? 'Data-base dos indicadores de conselho: ' + B3.label + '. ' : '') +
      'É uma comparação <b>por indicador</b>: não há nota ESG nem nota de pilar para o grupo B3. Negócios diferentes de academias: use como referência do padrão do mercado brasileiro, não como par direto.</div>';
    h += '<div class="filtros">' + sel('nano', y, years.map(function (x) { return [x, String(x) + (LAST_YEAR && x > LAST_YEAR ? ' (em curso)' : '')]; }), 'Ano (ver rótulo de cada indicador)') +
      sel('nsub', sub, [['todos', 'Todos os subsetores']].concat(subs.map(function (s) { return [s, s]; })), 'Subsetor da B3') +
      '<span class="nota-f">' + nEnt + ' empresa(s) com dado neste recorte, incluindo a Smart Fit. Com subsetor escolhido, a posição é recontada na tela a partir dos valores do motor.</span></div>';
    if (!subs.length) h += '<div class="faltando">O cadastro de subsetores do grupo B3 não está nos dados; o filtro por subsetor fica indisponível.</div>';

    /* 1. resumo da Smart Fit */
    h += '<section class="bloco"><h2>Smart Fit no recorte — ' + e(sub === 'todos' ? 'todos os subsetores' : sub) + ', ' + y + ' ' + miniStamp() + '</h2>' +
      '<div class="rolagem auto"><table class="tb"><thead><tr><th>Indicador</th><th>Smart Fit</th><th class="num">Posição no recorte</th><th>Mediana do recorte</th><th>Faixa</th><th>Leitura</th><th></th></tr></thead><tbody>';
    var blocks = '';
    inds.forEach(function (ind) {
      var rows = scores.filter(function (s) { return s.indicator_id === ind && s.fiscal_year === y && inSub(s.entity_id); });
      var me = rows.filter(function (s) { return s.entity_id === FOCAL; })[0], dir = b3Dir(ind), unit = (rows[0] || {}).unit || '';
      var vals = rows.map(function (r) { return r.value_num; }), med = median(vals), n = rows.length;
      var forced = (rows[0] || {}).publication_state === 'descriptive';
      var odir = dir || 1, descr = !dir;
      var pos = me ? posIn(rows, me.value_num, odir) : null;
      var leitura;
      if (!me) leitura = '<span class="semnota">Smart Fit sem valor neste indicador</span>';
      else if (n < 4) leitura = 'menos de 4 empresas no recorte: só dados';
      else if (descr) leitura = (me.value_num === med ? 'na mediana' : me.value_num > med ? 'acima da mediana' : 'abaixo da mediana') +
        ' · <span class="ref">sem direção de desempenho: ordem do maior para o menor valor, não é melhor nem pior</span>';
      else {
        var frac = (pos - 1) / (n - 1), better = dir > 0 ? me.value_num > med : me.value_num < med;
        leitura = (frac <= 0.25 ? 'quarto superior' : frac <= 0.5 ? 'metade superior' : frac <= 0.75 ? 'metade inferior' : 'quarto inferior') +
          (me.value_num === med ? '; na mediana' : better ? '; melhor que a mediana' : '; pior que a mediana') + (forced ? ' · definições não homogêneas (descritivo)' : '');
      }
      h += '<tr class="focal"><th scope="row"><span class="idc">' + e(ind) + '</span> ' + e(b3IndName(ind)) + '<div class="ref">' + e(dir > 0 ? 'maior é melhor' : dir < 0 ? 'menor é melhor' : 'sem direção') + '</div></th>' +
        '<td>' + (me ? '<span class="v">' + e(fmt(me.value_num)) + '</span> <span class="u">' + e(unit) + '</span>' : '<span class="abs abs-unk"><b>—</b> sem valor</span>') + '</td>' +
        '<td class="num">' + (pos !== null && n >= 4 ? '<b>' + pos + 'º</b> de ' + n + (descr ? ' <span class="ref">(ordem)</span>' : '') : '<span class="semnota">—</span>') + '</td>' +
        '<td>' + (med !== null ? e(fmt(med)) + ' <span class="u">' + e(unit) + '</span>' : '—') + '</td>' +
        '<td>' + (n ? e(fmt(Math.min.apply(null, vals))) + ' a ' + e(fmt(Math.max.apply(null, vals))) : '—') + '</td><td>' + leitura + '</td>' +
        '<td>' + (me && scoredInd[ind] ? '<button type="button" class="btn" data-ev="' + e(evKey(ind, FOCAL, y, 'b3')) + '">auditar</button>' : '') + '</td></tr>';

      /* bloco por indicador */
      blocks += '<section class="bloco" id="nac-' + e(ind) + '"><h2>' + e(ind) + ' — ' + e(b3IndName(ind)) + ' ' + miniStamp() + '</h2>';
      if (me && me.period_label) blocks += '<p class="ref">' + e(me.period_label) + '</p>';
      var meta = B3_IND[ind] || {};
      if (meta.rule_note || meta.source_table) blocks += '<p class="ref">' + e([meta.kind === 'proxy' ? 'PROXY de ' + (meta.of_indicator || '?') + ' (não é o indicador original)' : meta.kind === 'context' ? 'métrica de contexto' : '',
        meta.source_table ? 'fonte: ' + meta.source_table : '', meta.rule_note || ''].filter(Boolean).join(' · ')) + '</p>';
      if (n >= 2) blocks += stripChart(rows, dir, unit);
      var sorted = rows.slice().sort(function (a, b) { return dir < 0 ? a.value_num - b.value_num : b.value_num - a.value_num; });
      blocks += incTable('<tr><th class="num">' + (descr ? 'Ordem (maior valor primeiro; não é desempenho)' : 'Posição no recorte') + '</th><th>Empresa</th><th>Subsetor</th><th>Valor</th><th></th></tr>', sorted, function (r) {
        return '<tr class="' + (r.entity_id === FOCAL ? 'focal' : '') + '"><td class="num">' + (n >= 4 ? posIn(rows, r.value_num, odir) + 'º' + (descr ? ' <span class="ref">(ordem)</span>' : '') : '<span class="semnota">—</span>') + '</td>' +
          '<th class="emp">' + e(b3Name(r.entity_id)) + (r.entity_id === FOCAL ? ' ◀ foco' : '') + '</th><td><span class="ref">' + e(r.entity_id === FOCAL ? 'academias (foco)' : b3Sub(r.entity_id) || '—') + '</span></td>' +
          '<td><span class="v">' + e(fmt(r.value_num)) + '</span> <span class="u">' + e(r.unit || '') + '</span></td>' +
          '<td>' + (scoredInd[ind] ? '<button type="button" class="btn" data-ev="' + e(evKey(ind, r.entity_id, y, 'b3')) + '">auditar</button>' : '<span class="ref">' + e(cut(r.flags || '', 60)) + '</span>') + '</td></tr>';
      }, { chunk: 12, tcls: 'b3' });
      blocks += '</section>';
    });
    h += '</tbody></table></div></section>';

    var tinds = uniq(texts.filter(function (v) { return v.fiscal_year === y; }).map(function (v) { return v.indicator_id; })).sort();
    if (tinds.length) {
      h += '<section class="bloco"><h2>Respostas declaradas (Informe do Código de Governança) — ' + y + ' ' + miniStamp() + '</h2>' +
        '<p class="expl">Resposta da própria companhia no formato "pratique ou explique". São proxies dos indicadores citados: mostram o que a empresa declara, não a qualidade da prática.</p>' +
        '<div class="rolagem auto"><table class="tb"><thead><tr><th>Item</th><th>Smart Fit</th><th>Respostas no recorte</th></tr></thead><tbody>';
      tinds.forEach(function (ind) {
        var rs = texts.filter(function (v) { return v.indicator_id === ind && v.fiscal_year === y && inSub(v.entity_id); });
        var me = rs.filter(function (v) { return v.entity_id === FOCAL; })[0], cnt = {};
        rs.forEach(function (v) { cnt[v.value_text] = (cnt[v.value_text] || 0) + 1; });
        var meta = B3_IND[ind] || {};
        h += '<tr class="focal"><th scope="row"><span class="idc">' + e(ind) + '</span> ' + e(b3IndName(ind)) + (meta.rule_note ? '<div class="ref">' + e(cut(meta.rule_note, 200)) + '</div>' : '') + '</th>' +
          '<td>' + (me ? '<b>' + e(me.value_text) + '</b>' : '<span class="semnota">sem resposta nos dados</span>') + '</td><td>' +
          e(Object.keys(cnt).sort(function (a, b) { return cnt[b] - cnt[a]; }).map(function (k) { return k + ': ' + cnt[k]; }).join(' · ')) + ' <span class="ref">(' + rs.length + ' empresas)</span></td></tr>';
      });
      h += '</tbody></table></div></section>';
    }

    /* 2. lado a lado: pares globais × B3 */
    var both = inds.filter(function (ind) { return !!IDX.score.get(ind + '|' + FOCAL + '|' + y); });
    if (both.length) {
      h += '<section class="bloco"><h2>Smart Fit nos dois grupos, lado a lado — ' + y + '</h2>' +
        '<p class="expl">Os grupos não são somados nem ordenados juntos: datas-base e fontes diferem (pares globais: relatório do exercício; B3: última versão do FRE do ano-ref). A posição na B3 aqui é a do grupo inteiro.</p>' +
        '<div class="rolagem auto"><table class="tb"><thead><tr><th>Indicador</th><th>Valor entre academias</th><th class="num">Posição entre academias</th><th>Valor na base B3</th><th class="num">Posição na B3</th></tr></thead><tbody>';
      both.forEach(function (ind) {
        var g = IDX.score.get(ind + '|' + FOCAL + '|' + y), all = scores.filter(function (s) { return s.indicator_id === ind && s.fiscal_year === y; });
        var me = all.filter(function (s) { return s.entity_id === FOCAL; })[0], dir = b3Dir(ind);
        h += '<tr><th scope="row"><span class="idc">' + e(ind) + '</span> ' + e(b3IndName(ind)) + '</th>' +
          '<td>' + (g.value_num !== null && g.value_num !== undefined ? '<span class="v">' + e(fmt(g.value_num)) + '</span> <span class="u">' + e(g.unit || '') + '</span>' : '<span class="semnota">sem valor comparável</span>') + '</td>' +
          '<td class="num">' + (g.publication_state === 'ranked' && g.position !== null && g.position !== undefined ? '<b>' + e(g.position) + 'º</b> de ' + e(g.n_peers) : '<span class="semnota">sem posição</span>') + '</td>' +
          '<td>' + (me ? '<span class="v">' + e(fmt(me.value_num)) + '</span> <span class="u">' + e(me.unit || '') + '</span>' : '<span class="semnota">sem valor</span>') + '</td>' +
          '<td class="num">' + (me && dir && all.length >= 4 ? '<b>' + posIn(all, me.value_num, dir) + 'º</b> de ' + all.length : '<span class="semnota">sem posição</span>') + '</td></tr>';
      });
      h += '</tbody></table></div></section>';
    }
    return h + blocks;
  }

  /* ------------------------------------------------------------------ nota ESG, ranking, médias e sensibilidade
     Ciclo 3 (método v0.3). As duas telas só exibem o que o motor publicou em `method_v03`:
     nenhuma nota, posição ou média é calculada aqui. Nível (plena/indicativa) e confiança
     aparecem sempre ao lado da nota. */
  var M3 = obj(D.method_v03), M3_ON = !!D.method_v03 && Array.isArray(M3.esg);
  var LVL = { full: 'plena', indicative: 'indicativa', none: 'sem nota' };
  var CONF = { high: 'alta', medium: 'média', low: 'baixa' };
  var STAB = { estavel: 'estável', moderada: 'moderada', instavel: 'instável', sem_posicao: 'sem posição' };
  var SUPPORT = [['direct', 'dado direto'], ['calculated', 'calculado'], ['rubric', 'rubrica'], ['limit', 'limite'], ['estimated', 'estimativa'],
    ['proxy', 'proxy'], ['provisional', 'provisório'], ['penalized', 'penalizado'], ['imputed', 'imputado']];
  function lvlBadge(l) {
    return '<span class="lvl lvl-' + e(l || 'none') + '" title="' + (l === 'full' ? 'Nota plena pelo método v0.3: cobertura suficiente dos temas avaliados e do pilar inteiro, sem depender de indicador com 3 pares, de proxy ou só de rubricas. Continua sendo posição relativa entre poucas empresas.' :
      l === 'indicative' ? 'Nota indicativa: depende de regras de método (3 pares, redistribuição de temas, proxy, rubricas ou falta de pilar).' : 'Sem nota.') + '">' + e(LVL[l] || l || 'sem nota') + '</span>';
  }
  function confTxt(c) { return c ? '<span class="conf conf-' + e(c) + '">confiança ' + e(CONF[c] || c) + '</span>' : ''; }
  function m3Years() { return uniq(arr(M3.esg_ranking).map(function (r) { return r.fiscal_year; })).sort(); }
  function m3Year(q) {
    var ys = m3Years(), def = ys.indexOf(LAST_YEAR) >= 0 ? LAST_YEAR : ys[ys.length - 1], y = Number(param(q, 'eano', def));
    return ys.indexOf(y) >= 0 ? y : def;
  }
  function m3Pillar(ent, y, pl) { return arr(M3.pillars).filter(function (p) { return p.entity_id === ent && p.fiscal_year === y && p.pillar === pl; })[0] || null; }
  function pillarTd(ent, y, pl) {
    var p = m3Pillar(ent, y, pl);
    if (!p || p.score === null || p.score === undefined) {
      return '<td><span class="semnota">sem nota</span><div class="ref">' + e(p && p.level_reason ? cut(p.level_reason, 90) : 'sem linha de pilar') + '</div></td>';
    }
    var rel = Number(p.score) <= 15 ? '<div class="ref rel">posição relativa: último ou quase último entre os pares nos indicadores avaliados; não é nível absoluto</div>' :
      (Number(p.score) >= 90 ? '<div class="ref rel">posição relativa: primeiro ou quase primeiro entre poucos pares; não é nível absoluto</div>' : '');
    return '<td><span class="nota">' + e(fmt(p.score)) + '</span> ' + lvlBadge(p.level) + rel + '<div class="ref">cobertura ' + pct(p.evaluated_coverage) +
      ' dos temas avaliados · ' + pct(p.structural_coverage) + ' do pilar inteiro' + (p.confidence ? ' · confiança ' + e(CONF[p.confidence] || p.confidence) : '') + '</div></td>';
  }
  function supportTxt(sh) {
    if (!sh) return '—';
    var parts = [];
    SUPPORT.forEach(function (k) { var v = sh[k[0]]; if (v !== null && v !== undefined && Number(v) > 0.0005) parts.push(k[1] + ' ' + pct(v)); });
    return parts.length ? parts.join(' · ') : '—';
  }
  function renderEsg(q) {
    var h = '<div class="painel-h"><h1>Nota ESG, ranking e médias</h1>' + stamp('<b>método v0.3</b>') + '</div>';
    if (!M3_ON) return h + '<div class="faltando">Esta execução do motor não traz a nota ESG consolidada (método v0.3 desligado). Rode o motor com a configuração que liga <code>method_v03</code>.</div>';
    var y = m3Year(q), ys = m3Years();
    h += '<div class="alerta fixo"><b>' + e(M3.label || 'PRELIMINAR') + '.</b> ' + e(M3.note || '') +
      ' Posição relativa entre seis redes não é nível absoluto de sustentabilidade. A aba <a class="lnk" href="' + makeHash('sens', new URLSearchParams({ eano: y })) + '">Sensibilidade</a> mostra o quanto o ranking depende das regras.</div>';
    h += '<div class="filtros">' + sel('eano', y, ys.map(function (x) { return [x, 'Exercício ' + x]; }), 'Exercício') + '</div>';

    var rank = arr(M3.esg_ranking).filter(function (r) { return r.fiscal_year === y; }).sort(function (a, b) { return a.position - b.position; });
    var esg = arr(M3.esg).filter(function (r) { return r.fiscal_year === y && isMainEnt(r.entity_id); });
    var ranked = {}; rank.forEach(function (r) { ranked[r.entity_id] = r; });
    h += '<section class="bloco"><h2>Ranking ESG — ' + y + ' ' + miniStamp() + '</h2><div class="rolagem auto"><table class="tb esg"><thead><tr><th class="num">Posição</th><th>Empresa</th><th>Nota ESG</th>' +
      '<th class="col-barra">0–100</th><th>Ambiental</th><th>Social</th><th>Governança</th><th>Como a nota é composta</th></tr></thead><tbody>';
    function row(en, r) {
      var x = esg.filter(function (z) { return z.entity_id === en; })[0] || {};
      var has = x.score !== null && x.score !== undefined;
      return '<tr class="' + (en === FOCAL ? 'focal' : '') + '"><td class="num">' + (r ? '<b>' + e(r.position) + 'º</b>' : '<span class="semnota">—</span>') + '</td><th class="emp">' + e(entName(en)) + (en === FOCAL ? ' ◀ foco' : '') + '</th>' +
        '<td>' + (has ? '<span class="nota">' + e(fmt(x.score)) + '</span> ' + lvlBadge(x.level) + '<div class="ref">' + confTxt(x.confidence) +
          (x.renormalized ? ' · pesos renormalizados: usa só ' + e(String(x.pillars_used || '').replace(/,/g, ' + ')) : '') + '</div>' +
          (String(x.flags || '').indexOf('cenário C21b') >= 0 ? '<div class="ref rel" title="' + e(x.flags) + '">condicional: usa rubricas com piso legal não verificado no país da empresa</div>' :
            (String(x.flags || '').indexOf('piso global') >= 0 ? '<div class="ref rel" title="' + e(x.flags) + '">condicional: usa rubricas com piso legal não verificado em algum dos países do grupo</div>' : '')) +
          (String(x.flags || '').indexOf('USA ESTIMATIVA') >= 0 ? '<div class="ref rel">' + e(String(x.flags).split(' | ').filter(function (f) { return f.indexOf('USA ESTIMATIVA') === 0; })[0].toLowerCase()) + '</div>' : '')
          : '<span class="semnota">sem nota ESG</span><div class="ref">' + e(cut(x.reason || '', 110)) + '</div>') + '</td>' +
        '<td class="col-barra">' + (has ? '<svg class="mini-barra" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="mb-f" x="0" y="0" width="100" height="10"/><rect class="mb-v" x="0" y="0" width="' + Math.max(0.8, Number(x.score)) + '" height="10"/></svg>' : '') + '</td>' +
        pillarTd(en, y, 'E') + pillarTd(en, y, 'S') + pillarTd(en, y, 'G') + '<td><span class="ref">' + e(supportTxt(x.support_shares)) + '</span></td></tr>';
    }
    rank = rank.filter(function (r) { return r.position !== null && r.position !== undefined; });
    ranked = {}; rank.forEach(function (r) { ranked[r.entity_id] = r; });
    rank.forEach(function (r) { h += row(r.entity_id, r); });
    var partial = MAIN_ENT.filter(function (x) { var z = esg.filter(function (k) { return k.entity_id === x.entity_id; })[0]; return !ranked[x.entity_id] && z && z.score !== null && z.score !== undefined; });
    var none = MAIN_ENT.filter(function (x) { return !ranked[x.entity_id] && partial.indexOf(x) < 0; });
    if (partial.length) {
      h += '<tr class="sep"><td colspan="8"><b>ESG parcial — fora do ranking.</b> Empresas com nota em só dois pilares. A nota usa só esses dois, com os pesos renormalizados, e por isso não é comparável posição a posição com as de cima: a falta de um pilar pode favorecer a nota.</td></tr>';
      partial.forEach(function (x) { h += row(x.entity_id, null); });
    }
    if (none.length) {
      h += '<tr class="sep"><td colspan="8"><b>Sem nota ESG.</b></td></tr>';
      none.forEach(function (x) { h += row(x.entity_id, null); });
    }
    var ties = rank.filter(function (r) { return r.technical_tie_with; });
    h += '</tbody></table></div>';
    if (ties.length) h += '<p class="expl"><b>Empate técnico:</b> ' + e(ties.map(function (r) { return entName(r.entity_id) + ' com ' + String(r.technical_tie_with).split(',').map(entName).join(', '); }).join('; ')) +
      '. A diferença entre essas notas é menor que a variação que elas sofrem quando os pesos dos pilares mudam (cenários C07 a C09); a ordem entre elas não é sustentada.</p>';
    h += '<p class="ref">Cobertura "dos temas avaliados": parcela do peso dos temas em que o grupo tem pelo menos um indicador com ranking. Cobertura "do pilar inteiro": a mesma conta sobre todos os temas do pilar, inclusive os que ninguém divulga. ' +
      'Composição: parcela do peso da nota apoiada em cada tipo de evidência.</p></section>';

    var sbs = obj(M3.side_by_side), sr = arr(sbs.rows).filter(function (r) { return r.fiscal_year === y && isMainEnt(r.entity_id); });
    if (sr.length) {
      function sbsCell(score, level, pos, used) {
        if (score === null || score === undefined) return '<td><span class="semnota">sem nota ESG</span></td>';
        return '<td>' + (pos ? '<b>' + e(pos) + 'º</b> ' : '<span class="ref">parcial (' + e(String(used || '').replace(/,/g, ' + ')) + ')</span> ') + '<span class="nota">' + e(fmt(score)) + '</span> ' + lvlBadge(level) + '</td>';
      }
      h += '<section class="bloco"><h2>Duas versões lado a lado: com e sem "mulheres na liderança" na nota social — ' + y + '</h2>' +
        '<p class="expl">A nota oficial conta o indicador de mulheres na liderança como <b>indicativo</b>, embora as empresas definam "liderança" de formas diferentes. A auditoria independente pediu que a versão sem ele fosse mostrada junto. ' +
        'Onde as duas colunas discordam, o resultado depende dessa escolha, não dos dados.</p>' +
        '<div class="rolagem auto"><table class="tb"><thead><tr><th>Empresa</th><th>' + e(sbs.label_official || 'Oficial') + '</th><th>' + e(sbs.label_scenario || 'Sem o indicador') + '</th></tr></thead><tbody>';
      sr.sort(function (a, b) { return (a.official_position || 99) - (b.official_position || 99) || (b.official_score || 0) - (a.official_score || 0); }).forEach(function (r) {
        var differ = r.official_position !== r.scenario_position;
        var tieS = r.scenario_tie_with ? '<div class="ref rel">empate técnico com ' + e(String(r.scenario_tie_with).split(',').map(entName).join(', ')) + '</div>' : '';
        var tieO = r.official_tie_with ? '<div class="ref rel">empate técnico com ' + e(String(r.official_tie_with).split(',').map(entName).join(', ')) + '</div>' : '';
        h += '<tr class="' + (r.entity_id === FOCAL ? 'focal' : '') + '"><th scope="row">' + e(entName(r.entity_id)) + '</th>' + sbsCell(r.official_score, r.official_level, r.official_position, r.official_pillars_used).replace('</td>', tieO + '</td>') +
          sbsCell(r.scenario_score, r.scenario_level, r.scenario_position, r.scenario_pillars_used).replace('<td>', '<td class="' + (differ ? 'mudou' : '') + '">').replace('</td>', tieS + '</td>') + '</tr>';
      });
      h += '</tbody></table></div></section>';
    }
    var sbw = obj(M3.side_by_side_weights), wr = arr(sbw.rows).filter(function (r) { return r.fiscal_year === y && isMainEnt(r.entity_id); });
    if (wr.length) {
      var wCell = function (score, pos, used) {
        if (score === null || score === undefined) return '<td><span class="semnota">sem nota ESG</span></td>';
        return '<td>' + (pos ? '<b>' + e(pos) + 'º</b> ' : '<span class="ref">parcial (' + e(String(used || '').replace(/,/g, ' + ')) + ')</span> ') + '<span class="nota">' + e(fmt(score)) + '</span></td>';
      };
      h += '<section class="bloco"><h2>Pesos oficiais e pesos anteriores lado a lado — ' + y + '</h2>' +
        '<p class="expl">Os pesos oficiais (Ambiental 25%, Social 40%, Governança 35%) foram definidos <b>depois</b> de conhecidos os resultados com os pesos anteriores (30/35/35). ' +
        'A ordem dentro de um empate técnico depende dessa escolha; nenhuma liderança isolada é sustentada.</p>' +
        '<div class="rolagem auto"><table class="tb"><thead><tr><th>Empresa</th><th>Oficial (25/40/35)</th><th>Pesos anteriores (30/35/35)</th></tr></thead><tbody>';
      wr.sort(function (a, b) { return (a.official_position || 99) - (b.official_position || 99) || (b.official_score || 0) - (a.official_score || 0); }).forEach(function (r) {
        h += '<tr class="' + (r.entity_id === FOCAL ? 'focal' : '') + '"><th scope="row">' + e(entName(r.entity_id)) + '</th>' + wCell(r.official_score, r.official_position, r.official_pillars_used) +
          wCell(r.scenario_score, r.scenario_position, r.scenario_pillars_used).replace('<td>', '<td class="' + (r.official_position !== r.scenario_position ? 'mudou' : '') + '">') + '</tr>';
      });
      h += '</tbody></table></div></section>';
    }
    var mainBase = (obj(obj(M3.group_stats_bases).ESG).main) || 'all';
    var gs = arr(M3.group_stats).filter(function (g) { return g.fiscal_year === y && (g.scenario_id || 'official') === 'official' && (g.base || 'all') === (g.measure === 'ESG' ? mainBase : 'all'); });
    if (gs.length) {
      var nm = { ESG: 'Nota ESG', E: 'Ambiental', S: 'Social', G: 'Governança' };
      h += '<section class="bloco"><h2>Médias do grupo e posição da Smart Fit — ' + y + '</h2><div class="rolagem auto"><table class="tb"><thead><tr><th>Medida</th><th class="num">Empresas com nota</th><th class="num">Média</th><th class="num">Mediana</th>' +
        '<th>Melhor</th><th>Pior</th><th>Smart Fit</th><th class="num">Distância à média</th><th class="num">Distância à mediana</th></tr></thead><tbody>';
      ['ESG', 'E', 'S', 'G'].forEach(function (k) {
        var g = gs.filter(function (z) { return z.measure === k; })[0];
        if (!g) return;
        function d(v) { return v === null || v === undefined ? '<span class="semnota">—</span>' : (Number(v) > 0 ? '+' : '') + e(fmt(v)); }
        h += '<tr><th scope="row">' + e(nm[k] || k) + '</th><td class="num">' + e(g.n) + ' <span class="ref">(' + e(g.n_full) + ' plenas, ' + e(g.n_indicative) + ' indicativas)</span></td><td class="num">' +
          (g.mean === null ? '—' : e(fmt(g.mean))) + '</td><td class="num">' + (g.median === null ? '—' : e(fmt(g.median))) + '</td><td>' +
          (g.best === null ? '—' : e(fmt(g.best)) + ' <span class="ref">' + e(String(g.best_entity || '').split(',').map(entName).join(', ')) + '</span>') + '</td><td>' +
          (g.worst === null ? '—' : e(fmt(g.worst)) + ' <span class="ref">' + e(String(g.worst_entity || '').split(',').map(entName).join(', ')) + '</span>') + '</td><td class="focal">' +
          (g.focal_score === null || g.focal_score === undefined ? '<span class="semnota">sem nota</span>' : '<b>' + e(fmt(g.focal_score)) + '</b> ' + lvlBadge(g.focal_level) +
            (g.focal_position ? ' <span class="ref">' + e(g.focal_position) + 'º</span>' : '')) + '</td><td class="num">' + d(g.focal_minus_mean) + '</td><td class="num">' + d(g.focal_minus_median) + '</td></tr>';
      });
      h += '</tbody></table></div><p class="ref">Nota ESG: médias sobre ' + (mainBase === 'all_pillars' ? 'o ranking principal (empresas com os três pilares)' : 'as empresas com nota ESG') +
        '. Pilares: médias sobre todas as empresas com nota naquele pilar. Com poucas empresas, uma só nota desloca a média.</p></section>';
    }

    var tp = arr(M3.theme_profile).filter(function (t) { return t.fiscal_year === y && t.entity_id === FOCAL && (t.scenario_id || 'official') === 'official'; });
    if (tp.length) {
      h += '<section class="bloco"><h2>Smart Fit por tema — ' + y + '</h2><div class="rolagem auto"><table class="tb"><thead><tr><th>Pilar</th><th>Tema</th><th class="num">Nota do tema</th><th class="num">Mediana dos pares</th><th class="num">Diferença</th><th class="num">Indicadores</th></tr></thead><tbody>';
      tp.sort(function (a, b) { return a.pillar.localeCompare(b.pillar) || a.theme.localeCompare(b.theme); }).forEach(function (t) {
        h += '<tr><td>' + e(PILLAR_NAME[t.pillar] || t.pillar) + '</td><th scope="row">' + e(t.theme) + '</th><td class="num">' + (t.theme_score === null ? '—' : '<b>' + e(fmt(t.theme_score)) + '</b>') +
          '</td><td class="num">' + (t.peer_median_theme === null ? '—' : e(fmt(t.peer_median_theme))) + '</td><td class="num">' +
          (t.difference === null ? '—' : (Number(t.difference) > 0 ? '+' : '') + e(fmt(t.difference))) + '</td><td class="num">' + e(t.n_units) + '</td></tr>';
      });
      h += '</tbody></table></div><p class="ref">Só os temas em que a Smart Fit tem ao menos um indicador com nota. Detalhe por indicador em <a class="lnk" href="' + makeHash('tema', new URLSearchParams({ ano: y })) + '">Painel por tema</a>.</p></section>';
    }
    return h;
  }
  function renderSens(q) {
    var h = '<div class="painel-h"><h1>Sensibilidade do ranking ESG</h1>' + stamp('<b>método v0.3</b>') + '</div>';
    if (!M3_ON || !M3.sensitivity) return h + '<div class="faltando">Sem análise de sensibilidade nesta execução do motor.</div>';
    var S = obj(M3.sensitivity), y = m3Year(q), ys = m3Years();
    h += '<div class="alerta fixo"><b>Como ler.</b> Cada linha refaz a nota ESG mudando UMA regra de método ou UMA decisão. Posição igual em quase todas as linhas = resultado sustentado pelos dados; posição que muda = resultado que depende da regra. ' +
      'Os cenários de penalização e de imputação não são a nota oficial: mostram o que aconteceria se a ausência de divulgação fosse tratada como desempenho.</div>';
    h += '<div class="filtros">' + sel('eano', y, ys.map(function (x) { return [x, 'Exercício ' + x]; }), 'Exercício') + '</div>';
    var ents = MAIN_ENT.map(function (x) { return x.entity_id; });
    var rows = arr(S.rows).filter(function (r) { return r.fiscal_year === y && r.measure === 'ESG'; });
    var by = {}; rows.forEach(function (r) { by[r.scenario_id + '|' + r.entity_id] = r; });

    var st = arr(S.stability).filter(function (r) { return r.fiscal_year === y; });
    h += '<section class="bloco"><h2>Estabilidade da posição de cada empresa — ' + y + ' ' + miniStamp() + '</h2><div class="rolagem auto"><table class="tb"><thead><tr><th>Empresa</th><th class="num">Posição oficial</th><th class="num">Melhor</th><th class="num">Pior</th><th class="num">Faixa com as mesmas empresas</th>' +
      '<th class="num">Cenários com posição</th><th class="num">Iguais à oficial</th><th>Leitura</th></tr></thead><tbody>';
    ents.forEach(function (en) {
      var s = st.filter(function (z) { return z.entity_id === en; })[0] || {};
      h += '<tr class="' + (en === FOCAL ? 'focal' : '') + '"><th scope="row">' + e(entName(en)) + '</th><td class="num">' + (s.official_position ? '<b>' + e(s.official_position) + 'º</b>' : '<span class="semnota">—</span>') +
        '</td><td class="num">' + (s.min_position ? e(s.min_position) + 'º' : '—') + '</td><td class="num">' + (s.max_position ? e(s.max_position) + 'º' : '—') + '</td><td class="num">' +
        (s.min_position_same_base ? e(s.min_position_same_base) + 'º–' + e(s.max_position_same_base) + 'º' : '—') + '</td><td class="num">' +
        e(s.n_scenarios_ranked === undefined ? '—' : s.n_scenarios_ranked) + ' de ' + e(s.n_scenarios_total === undefined ? '—' : s.n_scenarios_total) + '</td><td class="num">' + e(s.n_same_as_official === undefined || s.n_same_as_official === null ? '—' : s.n_same_as_official) +
        '</td><td><span class="stab stab-' + e(s.stability_class || 'x') + '">' + e(STAB[s.stability_class] || s.stability_class || '—') + '</span></td></tr>';
    });
    h += '</tbody></table></div><p class="ref">"Melhor" e "Pior" juntam cenários em que o ranking principal tem números diferentes de empresas. "Faixa com as mesmas empresas" usa só os cenários em que o ranking principal tem exatamente as empresas do oficial, e é a leitura comparável.</p>';
    var g = arr(S.group).filter(function (r) { return r.fiscal_year === y; })[0];
    if (g) h += '<p class="expl">Grupo: os três primeiros ficam na mesma ordem em <b>' + e(g.top3_same_order) + '</b> de ' + e(g.n_scenarios_eligible) + ' cenários com ranking, e são as mesmas três empresas em <b>' + e(g.top3_same_set) +
      '</b>. Concordância mediana da ordem com a oficial (tau de Kendall): <b>' + (g.kendall_tau_median === null || g.kendall_tau_median === undefined ? '—' : e(fmt(g.kendall_tau_median))) + '</b> (1 = ordem idêntica).</p>';
    h += '</section>';

    h += '<section class="bloco"><h2>Posição e nota ESG por cenário — ' + y + '</h2><div class="rolagem auto"><table class="tb sens"><thead><tr><th>Cenário</th>';
    ents.forEach(function (en) { h += '<th class="' + (en === FOCAL ? 'focal' : '') + '">' + e(entName(en)) + '</th>'; });
    h += '</tr></thead><tbody>';
    arr(S.scenarios).forEach(function (sc) {
      h += '<tr class="' + (sc.scenario_id === 'C00' ? 'oficial' : '') + '"><th scope="row"><span class="idc">' + e(sc.scenario_id) + '</span> ' + e(sc.label) + '</th>';
      ents.forEach(function (en) {
        var r = by[sc.scenario_id + '|' + en], o = by['C00|' + en];
        if (!r || r.score === null || r.score === undefined) { h += '<td class="' + (en === FOCAL ? 'focal' : '') + '"><span class="semnota">sem nota</span></td>'; return; }
        var changed = o && o.position !== r.position;
        h += '<td class="' + (en === FOCAL ? 'focal' : '') + (changed ? ' mudou' : '') + '">' + (r.position ? '<b>' + e(r.position) + 'º</b> ' : '<span class="ref">parcial</span> ') + '<span class="u">' + e(fmt(r.score)) + '</span>' +
          (r.level === 'indicative' ? ' <span class="ref">ind.</span>' : '') + '</td>';
      });
      h += '</tr>';
    });
    h += '</tbody></table></div><p class="ref">"ind." = nota indicativa. "parcial" = nota com só dois pilares, fora do ranking principal e não comparável com as posicionadas. Célula destacada = posição diferente da oficial (C00).</p></section>';
    return h;
  }

  function renderB3(q) {
    var h = '<div class="painel-h"><h1>Grupo B3 — governança do conselho (ranking parcial)</h1>' + stamp('<b>seção separada: nunca cruzada com as academias</b>') + '</div>';
    if (!D.b3 || !Array.isArray(B3.indicator_scores)) return h + missingBox('b3.indicator_scores');
    var scores = B3.indicator_scores, years = uniq(scores.map(function (s) { return s.fiscal_year; })).sort();
    var partial = arr(EX.b3_partial_rankings).filter(function (r) { return r.ranking === 'pillar_G_partial'; });
    var y = Number(param(q, 'b3ano', years[years.length - 1])), ind = param(q, 'b3ind', partial.length ? 'parcial' : 'G01');
    if (years.indexOf(y) < 0) y = years[years.length - 1];
    var inds = uniq(scores.map(function (s) { return s.indicator_id; })).sort();
    h += '<div class="alerta fixo"><b>Data-base:</b> ' + e(B3.label || 'rótulo de data-base ausente nos dados') + '. Identificado pelo <b>ano-ref do FRE</b>, nunca como exercício. ' + e(B3.note || '') +
      '. Não é nota do pilar G nem ESG: só indicadores de composição do conselho. S08 usa o ano pelo ano-ref do FRE − 1.</div>';
    var nDiv = arr(B3.board_size_divergences).filter(function (d) { return d.fiscal_year === y; }).length;
    if (arr(B3.board_size_divergences).length) h += '<div class="alerta"><b>Tamanho do conselho divergente entre seções do FRE</b> (7.3, usada em G01, × 7.1D, usada em G03, na mesma versão): ' +
      nDiv + ' entidade(s) no ano-ref ' + y + '. Marcadas com ⚑, não excluídas.' + (B3_DIV[FOCAL + '|' + y] ? ' Smart Fit: ' + e(B3_DIV[FOCAL + '|' + y]) : '') + '</div>';
    h += '<div class="filtros">' + sel('b3ano', y, years.map(function (x) { return [x, String(x)]; }), 'Ano (conselho: ano-ref do FRE; S08: ano-ref − 1)') +
      sel('b3ind', ind, [['parcial', 'Governança (conselho) — parcial']].concat(inds.map(function (i) { return [i, i + ' — ' + indName(i)]; })), 'Ranking') +
      '<span class="nota-f">' + (Array.isArray(D.in_progress) ? D.in_progress.length + ' linha(s) de fotografias posteriores a ' + LAST_YEAR + ' ficam fora do ranking e não são exibidas.' : '') + '</span></div>';

    h += '<section class="bloco"><h2>Posição da Smart Fit no grupo B3 ' + miniStamp() + '</h2><div class="rolagem auto"><table class="tb"><thead><tr><th>Indicador</th><th>Rótulo do período (como vem nos dados)</th><th>Valor</th><th class="num">Posição</th><th class="num">Nota</th><th></th></tr></thead><tbody>';
    partial.filter(function (r) { return r.entity_id === FOCAL; }).sort(function (a, b) { return a.fiscal_year - b.fiscal_year; }).forEach(function (r) {
      h += '<tr class="focal"><td><b>Governança (conselho) — parcial</b></td><td>FRE ano-ref ' + e(r.fiscal_year) + ' — ' + e(B3.label || '') + '</td><td><span class="ref">agregado dos indicadores de conselho</span></td><td class="num">' +
        (r.position !== null ? e(r.position) + 'º de ' + e(r.n_ranked) : '<span class="semnota">sem posição</span>') + '</td><td class="num">' + (r.score !== null ? '<b>' + e(fmt(r.score)) + '</b>' : '<span class="semnota">sem nota</span>') + '</td><td></td></tr>';
    });
    scores.filter(function (s) { return s.entity_id === FOCAL; }).sort(function (a, b) { return a.indicator_id.localeCompare(b.indicator_id) || a.fiscal_year - b.fiscal_year; }).forEach(function (s) {
      var c = primary(cellsOf(s.indicator_id, FOCAL, s.fiscal_year, 'b3')) || {};
      var okv = s.value_num !== null && s.value_num !== undefined, ranked = s.publication_state === 'ranked' && s.score !== null && s.score !== undefined;
      h += '<tr><td><b>' + e(s.indicator_id) + '</b> ' + e(indName(s.indicator_id)) + '</td><td>' + e(s.period_label || (s.year_basis === 'fre_reference_year' ? 'FRE ano-ref ' + s.fiscal_year : 'ano ' + s.fiscal_year)) + '</td><td>' +
        (okv ? '<span class="v">' + e(fmt(s.value_num)) + '</span> <span class="u">' + e(s.unit || '') + '</span>' : hasVal(c) ? '<span class="v">' + e(valText(c)) + '</span>' : c.absence_category ? absBadge(c.absence_category) : '<span class="abs abs-unk"><b>?</b> sem valor nos dados</span>') +
        '</td><td class="num">' + (ranked ? e(s.position) + 'º de ' + e(s.n_peers) : '<span class="semnota">sem posição</span>') + '</td><td class="num">' + (ranked ? '<b>' + e(fmt(s.score)) + '</b>' : '<span class="semnota">sem nota (' + e((PUB[s.publication_state] || ['', s.publication_state])[1]) + ')</span>') +
        '</td><td><button type="button" class="btn" data-ev="' + e(evKey(s.indicator_id, FOCAL, s.fiscal_year, 'b3')) + '">auditar</button></td></tr>';
    });
    h += '</tbody></table></div></section>';

    if (ind === 'parcial') {
      var rows = partial.filter(function (r) { return r.fiscal_year === y; }).sort(function (a, b) { return (a.position === null ? 1e9 : a.position) - (b.position === null ? 1e9 : b.position); });
      h += '<section class="bloco"><h2>Governança (conselho) — parcial · FRE ano-ref ' + y + ' ' + miniStamp() + '</h2>' +
        '<p class="expl"><b>' + e(B3.label || '') + '.</b> PARCIAL: só indicadores de conselho; não é nota do pilar nem ESG. Posição relativa no grupo B3, não nível absoluto.</p>';
      if (!partial.length) h += '<div class="faltando">O agregado parcial de governança não está em <code>dashboard_data.json</code>; ele só aparece quando <code>rankings.csv</code> está ao lado do JSON na construção. Escolha um indicador (G01, G03, G07, S08) para ver os rankings por indicador.</div>';
      else if (!rows.length) h += '<div class="faltando">Não há ranking parcial para o FRE ano-ref ' + y + ' nos dados (o motor só o calculou para os anos com indicadores de conselho pontuados).</div>';
      else h += b3Table(rows.map(function (r) { return { ent: r.entity_id, pos: r.position, n: r.n_ranked, score: r.score, value: null, alerts: r.critical_alerts }; }), null, null, y);
      h += '</section>';
    } else {
      var rs = scores.filter(function (s) { return s.indicator_id === ind && s.fiscal_year === y; });
      var first = rs[0] || {}, fre = first.year_basis === 'fre_reference_year';
      h += '<section class="bloco"><h2>' + e(ind) + ' — ' + e(indName(ind)) + ' · ' + (fre ? 'FRE ano-ref ' + y : 'ano ' + y + ' (pelo ano-ref do FRE − 1)') + ' ' + miniStamp() + '</h2>' +
        '<p class="expl">' + (fre ? '<b>' + e(B3.label || '') + '.</b> ' : 'Ano atribuído pelo ano de referência do FRE − 1, como vem nos dados. ') +
        (first.publication_state === 'ranked' ? 'Ranking e nota por posto médio no grupo B3.' : 'Sem nota neste recorte: ' + e((PUB[first.publication_state] || ['', first.publication_state || 'sem dados'])[1]) +
          (/dropped_all_tied/.test(first.status || '') ? ' (todos os pares empatam: indicador retirado)' : '') + '.') + '</p>';
      if (!rs.length) h += '<div class="faltando">Sem linhas de ' + e(ind) + ' para o ano ' + y + ' no grupo B3.</div>';
      else {
        rs.sort(function (a, b) { return (a.position === null || a.position === undefined ? 1e9 : a.position) - (b.position === null || b.position === undefined ? 1e9 : b.position) || a.entity_id.localeCompare(b.entity_id); });
        h += b3Table(rs.map(function (s) {
          var ranked = s.publication_state === 'ranked' && s.score !== null && s.score !== undefined;
          return { ent: s.entity_id, pos: ranked ? s.position : null, n: s.n_peers, score: ranked ? s.score : null, value: s.value_num, unit: s.unit, label: s.period_label, s: s };
        }), ind, true, y);
      }
      h += '</section>';
    }
    return h;
  }
  function b3Table(rows, ind, withValue, y) {
    var head = '<tr><th class="num">Posição</th><th>Empresa (grupo B3)</th>' + (withValue ? '<th>Valor</th>' : '') + '<th class="num">Nota</th><th class="col-barra">Nota (0–100)</th>' +
      (withValue ? '<th class="col-ind">Rótulo do período (dados)</th><th></th>' : '<th>Alertas críticos</th>') + '</tr>';
    return incTable(head, rows, function (r) {
      var c = ind ? primary(cellsOf(ind, r.ent, y, 'b3')) || {} : {};
      var val = !withValue ? '' : '<td>' + (r.value !== null && r.value !== undefined ? '<span class="v">' + e(fmt(r.value)) + '</span> <span class="u">' + e(r.unit || '') + '</span>' :
        hasVal(c) ? '<span class="v">' + e(valText(c)) + '</span>' : c.absence_category ? absBadge(c.absence_category) : '<span class="abs abs-unk"><b>?</b> sem valor nos dados</span>') + '</td>';
      var dv = (!ind || ind === 'G01' || ind === 'G03') ? B3_DIV[r.ent + '|' + y] : null;
      return '<tr class="' + (r.ent === FOCAL ? 'focal' : '') + '"><td class="num">' + (r.pos !== null && r.pos !== undefined ? e(r.pos) + 'º' : '<span class="semnota">—</span>') + '</td><th class="emp">' + e(r.ent === FOCAL ? 'Smart Fit ◀ foco' : r.ent) +
        (dv ? ' <span class="ref" title="' + e(dv) + '">⚑ tamanho do conselho divergente entre seções</span>' : '') + '</th>' + val +
        '<td class="num">' + (r.score !== null && r.score !== undefined ? '<b>' + e(fmt(r.score)) + '</b>' : '<span class="semnota">sem nota</span>') + '</td><td class="col-barra">' +
        (r.score !== null && r.score !== undefined ? '<svg class="mini-barra" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="mb-f" x="0" y="0" width="100" height="10"/><rect class="mb-v" x="0" y="0" width="' + Math.max(0.8, Number(r.score)) + '" height="10"/></svg>' : '') + '</td>' +
        (withValue ? '<td class="col-ind"><span class="ref">' + e(r.label || '—') + '</span></td><td><button type="button" class="btn" data-ev="' + e(evKey(ind, r.ent, y, 'b3')) + '">auditar</button></td>' : '<td><span class="ref">' + e(r.alerts || '—') + '</span></td>') + '</tr>';
    }, { chunk: 60, tcls: 'b3' });
  }

  /* ------------------------------------------------------------------ roteamento e eventos */
  var RENDER = { esg: renderEsg, sens: renderSens, tema: renderTema, nacional: renderNacional, visao: renderVisao, ranking: renderRanking, comparacao: renderComparacao, cobertura: renderCobertura, evolucao: renderEvolucao,
    ddq: renderDdq, controversias: renderControversias, evidencias: renderEvidencias, b3: renderB3 };
  var lastTab = null;
  function render() {
    var st = parseHash(), q = st.q;
    var active = document.activeElement, fid = active && active.id && main.contains(active) ? active.id : null, selPos = null;
    if (fid && active.tagName === 'INPUT' && active.type === 'search') selPos = active.selectionStart;
    var keepScroll = lastTab === st.tab ? window.scrollY : 0;
    var yq = q.get('ano');
    nav.innerHTML = TABS.map(function (t, i) {
      var p = new URLSearchParams(); if (yq && t[0] !== 'b3' && t[0] !== 'controversias') p.set('ano', yq);
      return '<a href="' + makeHash(t[0], p) + '" class="aba' + (t[0] === st.tab ? ' ativa' : '') + (t[0] === 'b3' ? ' sep' : '') + '"' + (t[0] === st.tab ? ' aria-current="page"' : '') + '>' + (i + 1) + '. ' + e(t[1]) + '</a>';
    }).join('');
    afterRender = []; incTables = [];
    var html;
    try { html = RENDER[st.tab](q); }
    catch (err) {
      html = '<div class="faltando"><strong>Não foi possível montar esta tela.</strong> Os dados não têm o formato esperado (schema ' + e(D.schema_version || 'desconhecido') +
        '). Detalhe técnico: <code>' + e(err && err.message ? err.message : err) + '</code></div>';
      if (window.console) console.error(err);
    }
    main.innerHTML = '<div class="painel" data-tab="' + st.tab + '">' + html + '</div>';
    afterRender.forEach(function (f) { f(); });
    document.title = 'SEIB — ' + (TABS.filter(function (t) { return t[0] === st.tab; })[0] || ['', ''])[1] + ' (PRELIMINAR, não validado)';
    if (fid) { var el = document.getElementById(fid); if (el) { el.focus(); if (selPos !== null) try { el.setSelectionRange(selPos, selPos); } catch (err2) { /* sem seleção */ } } }
    window.scrollTo(0, keepScroll);
    lastTab = st.tab;
    var ev = q.get('ev');
    if (ev) openDrawer(ev); else closeDrawer();
  }

  document.addEventListener('click', function (ev) {
    var t = ev.target.closest ? ev.target.closest('[data-ev],[data-close],[data-scroll]') : null;
    if (ev.target === drawerBg) { setParams({ ev: null }); return; }
    if (!t) return;
    if (t.hasAttribute('data-close')) { setParams({ ev: null }); return; }
    if (t.hasAttribute('data-scroll')) {
      ev.preventDefault();
      var el = document.getElementById(t.getAttribute('data-scroll'));
      if (el) el.scrollIntoView({ block: 'start' });
      return;
    }
    lastFocus = t;
    setParams({ ev: t.getAttribute('data-ev') });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && !drawer.hidden) { setParams({ ev: null }); return; }
    if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.getAttribute && ev.target.getAttribute('data-ev') && ev.target.tagName !== 'BUTTON') {
      ev.preventDefault(); setParams({ ev: ev.target.getAttribute('data-ev') });
    }
  });
  document.addEventListener('change', function (ev) {
    var t = ev.target, c = {};
    if (t.getAttribute('data-param')) {
      c[t.getAttribute('data-param')] = t.value;
      if (t.getAttribute('data-param') === 'pilar') c.tema = null;
      setParams(c);
    } else if (t.getAttribute('data-check')) {
      c[t.getAttribute('data-check')] = t.checked ? '1' : '0';
      setParams(c);
    }
  });
  var searchTimer = null;
  document.addEventListener('input', function (ev) {
    var t = ev.target, name = t.getAttribute && t.getAttribute('data-search');
    if (!name) return;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(function () { var c = {}; c[name] = t.value; setParams(c, { replace: true }); }, 250);
  });
  window.addEventListener('hashchange', render);

  var sv = document.getElementById('selo-versao');
  if (sv) sv.textContent = 'modelo seib.scoring@' + (P.engine_version || '?') + ' · configuração ' + (P.config_version || '?') + ' · dados gerados em ' + String(D.generated_at || '?').slice(0, 10);
  render();
})();
