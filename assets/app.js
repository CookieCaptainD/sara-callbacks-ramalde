/* Renderização do dashboard de callbacks SARA — USF Ramalde */
(function () {
  'use strict';
  const D = window.SARA;
  if (!D) { document.addEventListener('DOMContentLoaded', init); return; }

  // Cores lidas das variáveis CSS para que os gráficos sigam o tema activo.
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  function cores() {
    return {
      paper: css('--paper') || '#F4F8FB',
      panel: css('--panel') || '#FFFFFF',
      ink: css('--ink') || '#11333A',
      ink2: css('--ink-2') || '#526A78',
      line: css('--line') || '#BFD3E3',
      signal: css('--signal') || '#A85C00',
      teal: css('--teal') || '#025688',
      slate: css('--slate') || '#1475B4',
      amber: css('--amber') || '#E8A33D',
      cats: [css('--teal'),css('--slate'),'#6d9a83','#9bb8a3','#476b8f','#8a6f9c','#b4622d']
    };
  }
  let COR = cores();
  const DIAS_PT = {Monday:'Segunda',Tuesday:'Terça',Wednesday:'Quarta',Thursday:'Quinta',Friday:'Sexta',Saturday:'Sábado',Sunday:'Domingo'};
  const MESES_PT = {'2026-01':'Jan','2026-02':'Fev','2026-03':'Mar','2026-04':'Abr','2026-05':'Mai','2026-06':'Jun','2026-07':'Jul'};

  const el = (id) => document.getElementById(id);
  const fmt = (n) => Number(n).toLocaleString('pt-PT');

  function baseLayout(extra) {
    return Object.assign({
      paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:COR.panel,
      font:{family:'"Avenir Next", "Segoe UI", Arial, sans-serif', size:12, color:COR.ink2},
      margin:{l:55,r:18,t:18,b:45},
      hoverlabel:{bgcolor:COR.ink, font:{color:COR.panel, size:12}},
      legend:{font:{color:COR.ink2}},
      showlegend:false
    }, extra || {});
  }
  function cfg() { return {responsive:true, displaylogo:false, modeBarButtonsToRemove:['lasso2d','select2d']}; }
  function plot(id, traces, layout) {
    const node = el(id);
    if (node && window.Plotly) Plotly.newPlot(node, traces, baseLayout(layout), cfg());
  }
  function bar(id, x, y, color, extra) {
    const t = {type:'bar', x:x, y:y, marker:{color:color, line:{width:0}},
      hovertemplate:'%{x}<br><b>%{y}</b><extra></extra>'};
    plot(id, [t], Object.assign({yaxis:{gridcolor:COR.line, zeroline:false}, xaxis:{showgrid:false}}, extra||{}));
  }

  function kpis() {
    const k = D.kpis;
    const r = D.tempos.resolucao_momento_estado_minutos.todos;
    const est = D.distribuicoes.estado.contagem;
    const cards = [
      {v:fmt(k.registos), l:'Chamadas registadas', d:'de 02-01 a 03-07-2026', n:'126 dias com atividade'},
      {v:k.agentes, l:'Profissionais identificados', d:'pelo nº mecanográfico', n:'+ '+fmt(D.por_agente['(sem número)']?D.por_agente['(sem número)'].n_chamadas:0)+' sem agente'},
      {v:k.taxa_fechamento.toFixed(1)+'%', l:'Chamadas fechadas', d:fmt(est.Fechado)+' / '+fmt(k.registos), n:fmt(est.Aberto)+' abertas, '+fmt(est['ccsp.callbackStatus.unsuccessful']||0)+' sem sucesso'},
      {v:k.mediana_resolucao.toFixed(1)+' min', l:'Resolução mediana', d:'Criação → Momento Estado', n:'P90 '+r.p90.toFixed(0)+' min · máx '+fmt(Math.round(r.max))+' min'}
    ];
    el('kpis').innerHTML = cards.map(c => `<div class="kpi"><div class="kpi-valor">${c.v}</div><div class="kpi-rotulo">${c.l}</div><div class="kpi-den">${c.d}</div><div class="kpi-nota">${c.n}</div></div>`).join('');
  }

  function etiqueta(tipo) {
    const m = {Facto:'facto',Inferência:'inferencia',Hipótese:'hipotese',Lacuna:'lacuna'};
    return `<span class="etiqueta ${m[tipo]||'lacuna'}">${tipo}</span>`;
  }
  function conclusoes() {
    const list = D.conclusoes[document.body.dataset.page] || [];
    const node = el('conclusoes');
    if (!node) return;
    node.innerHTML = list.map(c => `<div class="conclusao">${etiqueta(c[0])} ${c[1]} <span class="conclusao-fonte">${esc(c[2])}</span></div>`).join('');
  }
  function esc(s) { return String(s).replace(/[&<>]/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[m])); }

  function tabela(id, rows) {
    const node = el(id); if (node) node.innerHTML = rows;
  }

  /* ---------- Resumo ---------- */
  function paginaIndex() {
    const g = D.graficos;
    const serie = g.linha_chamadas_por_dia;
    const hex2rgba = (hex, a) => {
      const h = hex.replace('#','');
      const n = parseInt(h.length === 3 ? h.split('').map(c=>c+c).join('') : h, 16);
      return `rgba(${(n>>16)&255},${(n>>8)&255},${n&255},${a})`;
    };
    plot('chart-serie', [{type:'scatter',mode:'lines',x:serie.map(d=>d.data),y:serie.map(d=>d.n),
      line:{color:COR.teal,width:1.6},fill:'tozeroy',fillcolor:hex2rgba(COR.teal, 0.10),
      hovertemplate:'%{x}<br><b>%{y} chamadas</b><extra></extra>'}],
      {yaxis:{gridcolor:COR.line,zeroline:false,title:'Chamadas'},xaxis:{showgrid:false,nticks:18}});
    bar('chart-categorias', g.barra_por_categoria.map(d=>d.categoria), g.barra_por_categoria.map(d=>d.n), COR.cats,
      {xaxis:{tickangle:-20,showgrid:false}, margin:{l:55,r:15,t:15,b:85}});
    const est = D.distribuicoes.estado;
    bar('chart-estado', Object.keys(est), Object.values(est), [COR.teal,COR.signal,'#b4622d','#8a6f9c'],
      {xaxis:{showgrid:false},yaxis:{gridcolor:COR.line}});
  }

  /* ---------- Procura ---------- */
  function paginaProcura() {
    const t = D.temporal, g = D.graficos;
    bar('chart-hora', g.barra_por_hora.filter(d=>d.n>0).map(d=>d.hora+'h'), g.barra_por_hora.filter(d=>d.n>0).map(d=>d.n), COR.teal,
      {xaxis:{showgrid:false},yaxis:{gridcolor:COR.line}});
    const ds = t.por_dia_semana_nome;
    const ordem = ['Monday','Tuesday','Wednesday','Thursday','Friday'];
    bar('chart-dia-semana', ordem.map(k=>DIAS_PT[k]), ordem.map(k=>ds[k]||0), COR.cats.slice(0,5),
      {xaxis:{showgrid:false},yaxis:{gridcolor:COR.line}});
    // heatmap
    const hm = g.heatmap_dia_semana_hora;
    const dias = ['Monday','Tuesday','Wednesday','Thursday','Friday'];
    const horas = Object.keys(t.por_hora).map(Number).sort((a,b)=>a-b);
    const z = dias.map(d => horas.map(h => { const r = hm.find(x=>x.dia===d && x.hora===h); return r?r.n:0; }));
    plot('chart-heatmap', [{type:'heatmap',z:z,x:horas.map(h=>h+'h'),y:dias.map(d=>DIAS_PT[d]),
      colorscale:[[0,COR.panel],[0.5,'#6d9a83'],[1,COR.teal]],
      hovertemplate:'%{y} %{x}<br><b>%{z} chamadas</b><extra></extra>',colorbar:{title:'n',thickness:10}}],
      {xaxis:{showgrid:false},yaxis:{showgrid:false,autorange:'reversed'},margin:{l:75,r:20,t:15,b:45}});
    const meses = Object.keys(t.por_mes).sort();
    bar('chart-mes', meses.map(m=>MESES_PT[m]||m), meses.map(m=>t.por_mes[m]), COR.teal,
      {xaxis:{showgrid:false},yaxis:{gridcolor:COR.line}});
    const top = Object.entries(t.por_dia).sort((a,b)=>b[1]-a[1]).slice(0,10);
    tabela('tabela-top-dias', top.map(([d,n])=>`<tr><td>${d}</td><td class="num">${fmt(n)}</td></tr>`).join(''));
  }

  /* ---------- Agentes ---------- */
  function paginaAgentes() {
    const g = D.graficos, ag = D.por_agente;
    const barData = g.barra_por_agente.slice().sort((a,b)=>b.n-a.n);
    plot('chart-agente', [
      {type:'bar',x:barData.map(d=>d.mecanografico),y:barData.map(d=>d.fechadas),name:'Fechadas',
       marker:{color:COR.teal},hovertemplate:'%{x}<br>Fechadas: <b>%{y}</b><extra></extra>'},
      {type:'bar',x:barData.map(d=>d.mecanografico),y:barData.map(d=>d.abertas),name:'Abertas / outras',
       marker:{color:COR.signal},hovertemplate:'%{x}<br>Abertas: <b>%{y}</b><extra></extra>'}
    ], {barmode:'stack',xaxis:{type:'category',showgrid:false,tickangle:-30},yaxis:{gridcolor:COR.line},
      legend:{orientation:'h',x:0,y:1.12},margin:{l:55,r:15,t:35,b:80}});
    const rows = barData.map(d => {
      const a = ag[d.mecanografico] || {};
      const r = a.tempo_resolucao_min || {};
      const pico = a.horarios_pico ? a.horarios_pico.hora_mais_comum : null;
      const pctf = d.n ? (d.fechadas/d.n*100).toFixed(1) : '0';
      return `<tr><td><b>${esc(d.mecanografico)}</b></td><td class="num">${fmt(d.n)}</td><td class="num">${fmt(d.fechadas)}</td>`+
        `<td class="num">${pctf}%</td><td class="num">${(r.mediana||0).toFixed(1)}</td><td class="num">${(r.p90||0).toFixed(1)}</td>`+
        `<td class="num">${(r.max||0).toFixed(0)}</td><td class="num">${a.dias_ativos!=null?fmt(a.dias_ativos):''}</td><td>${pico!=null?pico+'h':''}</td></tr>`;
    }).join('');
    tabela('tabela-agentes', rows);
  }

  /* ---------- Tempos ---------- */
  function paginaTempos() {
    const dist = D.graficos.distribuicao_duracoes;
    const keys = Object.keys(dist);
    bar('chart-duracoes', keys, keys.map(k=>dist[k]), COR.cats.slice(0,3),
      {xaxis:{tickangle:-25,showgrid:false},margin:{l:55,r:15,t:15,b:85}});
    const r = D.tempos.resolucao_momento_estado_minutos;
    const ps = ['p50','p75','p90','p95','p99'];
    bar('chart-percentis', ps.map(p=>p.replace('p','P')), ps.map(p=>r[p]), COR.teal,
      {xaxis:{showgrid:false},yaxis:{gridcolor:COR.line,type:'log',title:'minutos'}});
    const pc = D.tempos.por_categoria;
    const cats = Object.keys(pc).filter(k=>pc[k]);
    plot('chart-tempos-cat', [
      {type:'bar',y:cats,x:cats.map(k=>pc[k].mediana),orientation:'h',name:'Mediana',marker:{color:COR.teal}},
      {type:'bar',y:cats,x:cats.map(k=>pc[k].p90),orientation:'h',name:'P90',marker:{color:COR.signal}}
    ], {barmode:'group',xaxis:{gridcolor:COR.line,type:'log'},yaxis:{showgrid:false},legend:{orientation:'h',x:0,y:1.12},margin:{l:120,r:20,t:35,b:45}});
    const pa = D.tempos.por_agente;
    const ags = Object.keys(pa).sort((a,b)=>(pa[b].mediana||0)-(pa[a].mediana||0));
    plot('chart-tempos-ag', [
      {type:'bar',y:ags,x:ags.map(k=>pa[k].mediana||0),orientation:'h',name:'Mediana',marker:{color:COR.teal}},
      {type:'bar',y:ags,x:ags.map(k=>pa[k].p90||0),orientation:'h',name:'P90',marker:{color:COR.signal}}
    ], {barmode:'group',xaxis:{gridcolor:COR.line,type:'log'},yaxis:{showgrid:false},legend:{orientation:'h',x:0,y:1.12},margin:{l:100,r:20,t:35,b:45}});
  }

  /* ---------- Utentes ---------- */
  function paginaUtentes() {
    const dist = D.utentes.distribuicao_numero_de_callbacks_por_utente;
    const keys = Object.keys(dist).map(Number).sort((a,b)=>a-b).filter(n=>n<=10);
    bar('chart-recorrencia', keys.map(String), keys.map(k=>dist[k]), COR.teal,
      {xaxis:{type:'category',title:'Callbacks por utente',showgrid:false},yaxis:{gridcolor:COR.line,title:'Utentes'}});
    const u = D.utentes;
    el('utentes-leitura').innerHTML = `
      <p><strong>${fmt(u.utentes_unicos)}</strong> utentes únicos.</p>
      <p><strong>${u.taxa_recorrencia_pct.toFixed(1)}%</strong> têm mais de uma chamada
      (${fmt(u.utentes_recorrentes_mais_de_1_chamada)} utentes, ${fmt(u.chamadas_de_utentes_recorrentes)} chamadas).</p>
      <p><strong>${fmt(u.casos_numero_callback_diferente_numero_utente)}</strong> registos com Nº Callback ≠ Nº Utente.</p>
      <p class="nota">Valores agregados. Nenhum número de utente é apresentado.</p>`;
  }

  /* ---------- Qualidade ---------- */
  function paginaQualidade() {
    const n = D.anomalias.nulos_por_coluna;
    const cols = Object.keys(n).filter(k=>n[k]>0).sort((a,b)=>n[b]-n[a]);
    bar('chart-nulos', cols, cols.map(k=>n[k]), COR.signal,
      {xaxis:{tickangle:-20,showgrid:false},yaxis:{gridcolor:COR.line},margin:{l:55,r:15,t:15,b:85}});
    const a = D.anomalias;
    const rows = [
      ['Chamadas > 2 horas', fmt(a.chamadas_mais_de_2h)],
      ['Chamadas > 1 hora', fmt(a.chamadas_mais_de_1h)],
      ['Resoluções em dia diferente', fmt(a.resolucao_em_dia_diferente)],
      ['Sem agente', fmt(n.Agente)],
      ['Sem classificação', fmt(n.Classificação)],
      ['Sem categoria', fmt(n.Categoria)],
      ['Momento estado sem resultado', fmt(a.momento_estado_sem_momento_result)],
      ['Interaction IDs duplicados', fmt(a.interaction_ids_duplicados)],
      ['Estados "unsuccessful"', fmt(D.distribuicoes.estado['ccsp.callbackStatus.unsuccessful']||0)],
      ['Linhas com data inválida (excluídas)', fmt(D.meta.registos_com_data_invalida)],
      ['Cabeçalhos repetidos removidos', fmt(D.meta.linhas_cabecalho_repetidas_removidas)]
    ];
    tabela('tabela-qualidade', rows.map(([k,v])=>`<tr><td>${k}</td><td class="num">${v}</td></tr>`).join(''));
    el('qualidade-nota').innerHTML = `<p>O export SARA é paginado (529 folhas) e repete o cabeçalho em cada página. Foram removidos ${fmt(D.meta.linhas_cabecalho_repetidas_removidas)} cabeçalhos e ${fmt(D.meta.registos_com_data_invalida)} linhas com data inválida, restando <strong>${fmt(D.meta.registos_validos)}</strong> registos.</p>
      <p class="nota">Denominador de todas as percentages neste site: ${fmt(D.meta.registos_validos)} registos válidos.</p>`;
  }

  const paginas = {index:paginaIndex,procura:paginaProcura,agentes:paginaAgentes,
    tempos:paginaTempos,utentes:paginaUtentes,qualidade:paginaQualidade};

  function aplicarTema(tema) {
    document.documentElement.setAttribute('data-theme', tema);
    COR = cores();
    try { localStorage.setItem('sara-tema', tema); } catch (e) {}
    const btn = el('tema-btn'), rot = el('tema-rotulo');
    if (btn) {
      btn.setAttribute('aria-pressed', tema === 'escuro' ? 'true' : 'false');
      btn.setAttribute('aria-label', tema === 'escuro' ? 'Mudar para tema claro' : 'Mudar para tema escuro');
    }
    if (rot) rot.textContent = tema === 'escuro' ? 'Escuro' : 'Claro';
  }

  function temaInicial() {
    // Parâmetro de URL permite partilhar um link com o tema escolhido.
    const param = new URLSearchParams(location.search).get('tema');
    if (param === 'claro' || param === 'escuro') return param;
    try {
      const salvo = localStorage.getItem('sara-tema');
      if (salvo === 'claro' || salvo === 'escuro') return salvo;
    } catch (e) {}
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'escuro' : 'claro';
  }

  function render() {
    if (!D || !window.Plotly) return;
    kpis(); conclusoes();
    (paginas[document.body.dataset.page] || function(){})();
  }

  function init() {
    aplicarTema(temaInicial());
    render();
    const btn = el('tema-btn');
    if (btn) btn.addEventListener('click', function () {
      const actual = document.documentElement.getAttribute('data-theme');
      aplicarTema(actual === 'escuro' ? 'claro' : 'escuro');
      render(); // redesenha os gráficos com as cores do novo tema
    });
  }
  // Com scripts defer, readyState já é "interactive": chamar init() aqui e
  // também no DOMContentLoaded faria dois newPlot seguidos e deixava as barras
  // com 1 px de largura. Escolher exactamente um caminho.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true});
  else init();
})();
