/* Gráficos do relatório PDF — desenhados em claro, independentes do tema do site. */
(function () {
  'use strict';
  const D = window.SARA;
  if (!D || !window.Plotly) return;
  const TEAL = '#025688', SLATE = '#1475B4', LINE = '#BFD3E3', INK = '#526A78';
  const cfg = {responsive:true, displaylogo:false, staticPlot:true};
  const base = (extra) => Object.assign({
    paper_bgcolor:'#fff', plot_bgcolor:'#fff',
    font:{family:'Figtree, sans-serif', size:11, color:INK},
    margin:{l:55,r:15,t:12,b:42}, showlegend:false,
    hoverlabel:{bgcolor:'#11333A',font:{color:'#fff',size:11}}
  }, extra||{});
  function plot(id, traces, layout) {
    const n = document.getElementById(id);
    if (n) Plotly.newPlot(n, traces, base(layout), cfg);
  }

  const g = D.graficos;
  const serie = g.linha_chamadas_por_dia;
  plot('graf-rel-serie', [{type:'scatter',mode:'lines',x:serie.map(d=>d.data),y:serie.map(d=>d.n),
    line:{color:TEAL,width:1.4},fill:'tozeroy',fillcolor:'rgba(2,86,136,0.08)'}],
    {yaxis:{gridcolor:LINE,title:'Chamadas'},xaxis:{showgrid:false,nticks:16}});

  const cats = g.barra_por_categoria;
  plot('graf-rel-cat', [{type:'bar',x:cats.map(c=>c.categoria||'(vazio)'),y:cats.map(c=>c.n),
    marker:{color:['#0d6b5b','#3b7f6e','#6d9a83','#9bb8a3','#476b8f','#8a6f9c','#b4622d']}}],
    {xaxis:{showgrid:false,tickangle:-18},yaxis:{gridcolor:LINE},margin:{l:55,r:15,t:12,b:80}});

  const horas = g.barra_por_hora.filter(h=>h.n>0);
  plot('graf-rel-hora', [{type:'bar',x:horas.map(h=>h.hora+'h'),y:horas.map(h=>h.n),marker:{color:TEAL}}],
    {xaxis:{showgrid:false},yaxis:{gridcolor:LINE}});

  const ag = g.barra_por_agente.slice().sort((a,b)=>b.n-a.n);
  plot('graf-rel-ag', [
    {type:'bar',x:ag.map(a=>a.mecanografico),y:ag.map(a=>a.fechadas),name:'Fechadas',marker:{color:TEAL}},
    {type:'bar',x:ag.map(a=>a.mecanografico),y:ag.map(a=>a.abertas),name:'Abertas/outras',marker:{color:'#A85C00'}}
  ], {barmode:'stack',showlegend:true,legend:{orientation:'h',x:0,y:1.15},
    xaxis:{type:'category',showgrid:false,tickangle:-28},yaxis:{gridcolor:LINE},margin:{l:55,r:15,t:40,b:80}});

  const dur = g.distribuicao_duracoes;
  plot('graf-rel-dur', [{type:'bar',x:Object.keys(dur),y:Object.values(dur),marker:{color:SLATE}}],
    {xaxis:{showgrid:false,tickangle:-22},yaxis:{gridcolor:LINE},margin:{l:55,r:15,t:12,b:80}});

  // O botão espera que todos os gráficos estejam desenhados antes de imprimir.
  document.getElementById('btn-imprimir').addEventListener('click', function () {
    const nodes = Array.prototype.slice.call(document.querySelectorAll('.chart'));
    Promise.all(nodes.map(n => n.data ? Promise.resolve() : new Promise(r => setTimeout(r, 250))))
      .then(() => window.print());
  });
})();
