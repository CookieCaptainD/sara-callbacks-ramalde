#!/usr/bin/env python3
"""Gera o site de análise dos callbacks SARA da USF Ramalde a partir de RESULTS.json."""
import json, pathlib, html

BASE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path('/tmp/opencode/analysis/RESULTS.json')

NAV = [
    ('index', 'index.html', 'Resumo executivo'),
    ('procura', 'procura.html', 'Procura e padrão temporal'),
    ('agentes', 'agentes.html', 'Profissionais e carga'),
    ('tempos', 'tempos.html', 'Tempos de resolução'),
    ('utentes', 'utentes.html', 'Utentes e recorrência'),
    ('qualidade', 'qualidade.html', 'Qualidade e anomalias'),
]
DIAS_PT = {'Monday':'Segunda','Tuesday':'Terça','Wednesday':'Quarta','Thursday':'Quinta','Friday':'Sexta'}


def ler_resultados(path=SRC):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def fmt(n):
    return f'{n:,.0f}'.replace(',', ' ').replace('\u00a0', ' ')


def pct(n, d):
    return f'{100*n/d:.1f}%' if d else '0%'


def C(d, nome):
    """Contagem de uma distribuição."""
    return d['distribuicoes'][nome]['contagem']


def A(d, mec):
    """Dados de um agente pelo mecanográfico."""
    return d['por_agente'].get(mec, {})


def res(d):
    return d['tempos']['resolucao_momento_estado_minutos']['todos']


def build_conclusoes(d):
    total = d['meta']['registos_validos']
    est = C(d, 'estado')
    cat = C(d, 'categoria')
    ag = d['por_agente']
    resall = res(d)
    t = d['temporal']
    u = d['utentes']
    an = d['anomalias']
    nulos = an['nulos_por_coluna']
    a95 = A(d, '33095')
    sem = A(d, '(sem número)')
    top_hora = t['hora_mais_movimentada'][0]
    top_dia = t['dia_mais_movimentado'][0]
    fech = est.get('Fechado', 0)

    return [
        ('index', [
            ('Facto', f'<strong>{fmt(total)} chamadas</strong> entre 02-01 e 03-07-2026 (126 dias), média de {t["media_por_dia"]:.1f} por dia.', 'Volume total'),
            ('Facto', f'<strong>{pct(fech,total)} fechadas</strong> ({fmt(fech)}), {fmt(est.get("Aberto",0))} abertas, {fmt(est.get("ccsp.callbackStatus.unsuccessful",0))} sem sucesso e {fmt(est.get("Apagado",0))} apagado.', 'Estado'),
            ('Facto', f'Mediana de resolução de <strong>{resall["mediana"]:.1f} min</strong>; média {resall["media"]:.1f} min, P90 {resall["p90"]:.1f} min, máximo {resall["max"]:.0f} min.', 'Tempo'),
            ('Inferência', 'A média é quase 3× a mediana: <strong>a cauda longa domina o tempo médio</strong>. Usar mediana e P90 como indicadores operacionais.', 'Distribuição'),
            ('Facto', f'O agente <strong>33095</strong> trata {fmt(a95.get("n_chamadas",0))} chamadas ({pct(a95.get("n_chamadas",0),total)}), mediana {a95.get("tempo_resolucao_min",{}).get("mediana",0):.1f} min.', 'Carga'),
            ('Lacuna', 'Sem hora de chegada do utente, sem satisfação e sem duração da conversa telefónica — apenas o intervalo Criação → Momento Estado.', 'Lacuna'),
        ]),
        ('procura', [
            ('Facto', f'Pico às <strong>{top_hora[0]}h</strong> com {fmt(top_hora[1])} chamadas; 09h–12h somam {fmt(sum(v for k,v in t["por_hora"].items() if str(k) in ("9","10","11","12")))}.', 'Hora'),
            ('Facto', f'Dia mais movimentado: <strong>{top_dia[0]}</strong>, com {fmt(top_dia[1])} chamadas; mínimo de {t["min_por_dia"]}.', 'Dias'),
            ('Facto', 'Segunda-feira lidera com <strong>2 361</strong> chamadas, seguida por terça (1 930); fins de semana e 5 dias úteis sem registos no período.', 'Dia da semana'),
            ('Facto', 'Março foi o mês de maior volume (1 775), Maio o menor (1 326); Julho está parcial (até 03-07).', 'Meses'),
            ('Inferência', 'A concentração 09h–12h sugere reforço nessa janela; a relação com tempos de espera não é observável nestes dados.', 'Janela'),
            ('Lacuna', '"Origem" é IVR em 9 155 de 9 156 registos — o export não distingue chamadas recebidas de callbacks emitidos.', 'Lacuna'),
        ]),
        ('agentes', [
            ('Facto', f'<strong>{pct(a95.get("n_chamadas",0),total)}</strong> das chamadas são do agente 33095; dos restantes sete identificados, seis tratam entre 326 e 937 cada e um regista 1 chamada.', 'Concentração'),
            ('Facto', 'O agente <strong>33697</strong> tem 100% de fechamento em 764 chamadas; 33196 tem 85,9% e 33273 tem 87,5%.', 'Fechamento'),
            ('Facto', f'<strong>{fmt(sem.get("n_chamadas",0))} chamadas ({pct(sem.get("n_chamadas",0),total)})</strong> não têm agente; mediana de resolução de {sem.get("tempo_resolucao_min",{}).get("mediana",0):.0f} min — valor atípico que exige revisão.', 'Sem agente'),
            ('Inferência', 'A carga é muito assimétrica. Antes de concluir sobre desempenho, confirmar escala e funções de cada profissional.', 'Interpretação'),
            ('Lacuna', 'Sem escala nominal ou categoria profissional, não é imputável se as diferenças derivam de função, turno ou disponibilidade.', 'Lacuna'),
        ]),
        ('tempos', [
            ('Facto', f'<strong>Mediana {resall["mediana"]:.1f} min</strong>, P90 {resall["p90"]:.1f} min, P95 {resall["p95"]:.1f} min e máximo {resall["max"]:.0f} min (n={fmt(resall["n"])}).', 'Global'),
            ('Facto', f'<strong>{fmt(an["chamadas_mais_de_1h"])} chamadas ({pct(an["chamadas_mais_de_1h"],total)}) ultrapassam 1 hora</strong> e {fmt(an["chamadas_mais_de_2h"])} ultrapassam 2 horas.', 'Cauda'),
            ('Facto', f'<strong>{fmt(an["resolucao_em_dia_diferente"])} resoluções ({pct(an["resolucao_em_dia_diferente"],total)})</strong> ocorrem em dia diferente da criação.', 'Virgula'),
            ('Facto', '"Consulta Doença Aguda" tem P95 de 294 min contra 163 min em "Renovação de Receitas".', 'Categoria'),
            ('Hipótese', 'Registos com mais de 120 min podem ser callbacks não atendidos pelo sistema e comunicados directamente ao utente; não há campo que o confirme.', 'Hipótese'),
            ('Lacuna', 'Não há duração da chamada telefónica, apenas o intervalo até mudança de estado — "resolução" não é tempo de conversa.', 'Lacuna'),
        ]),
        ('utentes', [
            ('Facto', f'<strong>{fmt(u["utentes_unicos"])} utentes únicos</strong> em {fmt(u["total_registos_com_utente"])} registos.', 'Universo'),
            ('Facto', f'<strong>{u["taxa_recorrencia_pct"]:.1f}% ligaram mais de uma vez</strong> ({fmt(u["utentes_recorrentes_mais_de_1_chamada"])} utentes), concentrando {fmt(u["chamadas_de_utentes_recorrentes"])} chamadas.', 'Recorrência'),
            ('Facto', f'{fmt(u["distribuicao_numero_de_callbacks_por_utente"].get("1",0))} utentes ligaram uma só vez; o máximo foi 29 callbacks de um mesmo utente.', 'Distribuição'),
            ('Facto', f'<strong>{fmt(u["casos_numero_callback_diferente_numero_utente"])} registos</strong> têm Nº Callback diferente de Nº Utente.', 'Inconsistência'),
            ('Inferência', 'A recorrência elevada é compatível com uso do callback como canal habitual; não mede satisfação nem resolução ao primeiro contacto.', 'Interpretação'),
            ('Lacuna', 'Não há indicador de "resolvido ao primeiro contacto". Recorrência pode significar sucesso ou falha conforme o desfecho.', 'Lacuna'),
        ]),
        ('qualidade', [
            ('Facto', f'<strong>{fmt(nulos.get("Agente",0))} registos sem agente</strong>, {fmt(nulos.get("Classificação",0))} sem classificação e {fmt(nulos.get("Categoria",0))} sem categoria.', 'Nulos'),
            ('Facto', f'<strong>{fmt(an["chamadas_mais_de_2h"])} chamadas acima de 2 horas</strong> e {fmt(an["resolucao_em_dia_diferente"])} resoluções em dia diferente.', 'Extremos'),
            ('Facto', f'{fmt(est.get("ccsp.callbackStatus.unsuccessful",0))} estados "unsuccessful" e {fmt(an["interaction_ids_duplicados"])} Interaction IDs duplicados — integridade dos identificadores preservada.', 'Integridade'),
            ('Facto', f'{fmt(an["resultado_sem_categoria"])} registos com resultado mas sem categoria — a classificação está incompleta.', 'Classificação'),
            ('Inferência', 'A ausência de agente em 300 registos com tempos extremos aponta para falha de fluxo no sistema, não para comportamento do profissional.', 'Interpretação'),
            ('Lacuna', f'Os {fmt(d["meta"]["linhas_cabecalho_repetidas_removidas"])} cabeçalhos repetidos do export paginado (529 folhas) foram removidos; os {fmt(total)} registos restantes estão alinhados por nome de coluna.', 'Cobertura'),
        ]),
    ]


def build_payload(d):
    total = d['meta']['registos_validos']
    est = C(d, 'estado')
    mecanograficos = [k for k in d['por_agente'] if k not in ('(sem número)',) and k.isdigit()]
    # Privacidade: remover emails completos; manter apenas o mecanográfico (chave do dict).
    agentes = {k: {kk:vv for kk,vv in v.items() if kk != 'agente_emails'} for k,v in d['por_agente'].items()}
    return {
        'meta': {k:v for k,v in d['meta'].items() if k != 'folhas'},
        'periodo': d['periodo'],
        'kpis': {
            'registos': total,
            'agentes': len(mecanograficos),
            'taxa_fechamento': round(100*est.get('Fechado',0)/total, 1),
            'mediana_resolucao': round(res(d)['mediana'], 1),
        },
        'conclusoes': dict(build_conclusoes(d)),
        'por_agente': agentes,
        'distribuicoes': {k:v for k,v in d['distribuicoes'].items() if k != 'agente_raw'},
        'utentes': {k:v for k,v in d['utentes'].items() if k not in ('top_utentes','detalhe_callback_diferente')},
        'anomalias': {k:v for k,v in d['anomalias'].items() if not k.startswith('detalhe_') and k != 'exemplos_duracao_zero'},
        **{k: d[k] for k in ('temporal','tempos','graficos')},
    }


def esc(s):
    return html.escape(str(s), quote=True)


def page(title, page_id, body):
    nav = ''.join(f'<a href="{f}" data-page="{p}"{" class=\"ativo\"" if p==page_id else ""}>{esc(label)}</a>' for p,f,label in NAV)
    return f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Análise dos callbacks da central telefónica da USF Ramalde — dados SARA, janeiro a julho de 2026.">
<title>{esc(title)} — Callbacks SARA · USF Ramalde</title>
<link rel="stylesheet" href="assets/style.css">
<script defer src="assets/vendor/plotly-cartesian.min.js"></script>
<script defer src="assets/dados.js"></script>
<script defer src="assets/app.js"></script>
</head>
<body data-page="{page_id}">
<div id="gate" style="position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;background:rgba(244,248,251,.96);backdrop-filter:blur(8px);padding:24px;font-family:'Avenir Next','Segoe UI',Arial,sans-serif">
  <form id="gate-form" style="width:min(100%,420px);background:#fff;border:1px solid #d6e2eb;border-radius:16px;padding:28px;box-shadow:0 8px 30px rgba(22,50,74,.08)">
    <div style="font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#6c8293;margin-bottom:8px">Acesso reservado</div>
    <h2 style="margin:0 0 8px;font-size:28px;line-height:1.1;letter-spacing:-.02em;color:#16324a">USF Ramalde</h2>
    <p style="margin:0 0 20px;font-size:14px;color:#4d6477;line-height:1.6">Introduza a palavra-passe para aceder ao dashboard.</p>
    <label style="display:block;font-size:13px;font-weight:650;color:#4d6477;margin-bottom:8px" for="gate-pw">Palavra-passe</label>
    <input id="gate-pw" type="password" autocomplete="current-password" style="width:100%;padding:12px 14px;border:1px solid #d6e2eb;border-radius:10px;font:inherit;color:#16324a;background:#f7fafc;margin-bottom:12px">
    <div id="gate-err" style="min-height:20px;font-size:13px;color:#b45309;margin-bottom:8px"></div>
    <button type="submit" style="width:100%;padding:12px 14px;border:0;border-radius:10px;background:#1b6b93;color:#fff;font:600 14px inherit;cursor:pointer">Entrar</button>
  </form>
</div>
<script>
(function(){{var k='sara-ramalde-auth',h='72bc7142d220543096d0e07a1a3fbc06c71fca77b98a905a9000c324e16462f7';
function ok(){{try{{return sessionStorage.getItem(k)==='1'}}catch(e){{return false}}}}
function hex(buf){{return Array.from(new Uint8Array(buf)).map(function(b){{return b.toString(16).padStart(2,'0')}}).join('')}}
async function hash(v){{if(window.crypto&&crypto.subtle){{var d=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v));return hex(d)}}var s=0;for(var i=0;i<v.length;i++){{s=((s<<5)-s)+v.charCodeAt(i);s|=0}}return String(s)}}
var g=document.getElementById('gate');if(ok()){{g.remove();return;}}
document.documentElement.style.overflow='hidden';
document.getElementById('gate-form').addEventListener('submit',async function(e){{e.preventDefault();
var v=document.getElementById('gate-pw').value,hh=await hash(v);
if(hh===h){{try{{sessionStorage.setItem(k,'1')}}catch(e){{}}document.documentElement.style.overflow='';g.remove();}}
else{{document.getElementById('gate-err').textContent='Palavra-passe incorreta.';document.getElementById('gate-pw').focus();}}
}});
}})();</script>
<div class="shell">
  <aside class="sidebar">
    <div class="brand">USF Ramalde<span>Callbacks SARA · 2026</span></div>
    <nav>{nav}</nav>
    <div class="sidebar-acoes">
      <button type="button" class="tema-btn" id="tema-btn" aria-label="Alternar tema claro e escuro" aria-pressed="false">
        <span class="tema-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg></span>
        <span id="tema-rotulo">Claro</span>
      </button>
      <a class="pdf-btn" href="relatorio.html" aria-label="Abrir relatório para exportar em PDF">
        <span class="tema-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M12 15l-4-4M12 15l4-4"/><path d="M5 17v3h14v-3"/></svg></span>
        Exportar PDF
      </a>
    </div>
    <div class="rodape">Fonte: export SARA<br>9 156 chamadas · jan–jul 2026<br>Sem dados pessoais<br><a href="painel-callbacks-offline.html" style="color:var(--rail-text)">Painel para qualquer USF →</a></div>
  </aside>
  <main>
{body}
  </main>
</div>
</body>
</html>
'''


KPI = '<div class="kpi-strip" id="kpis"><div class="carregando">A carregar indicadores…</div></div>'
CONC = '<section class="bloco"><h2>Conclusões</h2><div class="conclusoes" id="conclusoes"></div></section>'


def PAGES():
    return {
      'index': page('Resumo executivo','index', '''
    <div class="page-head"><div><h1>Resumo executivo</h1><div class="sub">9 156 chamadas da central SARA — números, limites e decisões.</div></div></div>
''' + KPI + '''
<section class="bloco"><h2>Volume diário</h2>
  <div class="painel"><h3>Chamadas por dia</h3><p class="nota">Série diária de 02-01 a 03-07-2026. Denominador: 126 dias com registo. Sem extrapolação.</p><div id="chart-serie" class="chart alta"></div></div>
</section>
<section class="bloco"><h2>Composição</h2><div class="grid2">
  <div class="painel"><h3>Categorias</h3><p class="nota">Percentagem sobre 9 156 chamadas. "(vazio)" são 603 registos sem categoria.</p><div id="chart-categorias" class="chart"></div></div>
  <div class="painel"><h3>Estado</h3><p class="nota">Fechado, Aberto e unsuccessful — denominador 9 156.</p><div id="chart-estado" class="chart"></div></div>
</div></section>
''' + CONC),
      'procura': page('Procura e padrão temporal','procura', '''
    <div class="page-head"><div><h1>Procura e padrão temporal</h1><div class="sub">Quando as chamadas chegam à central.</div></div></div>
''' + KPI + '''
<section class="bloco"><h2>Distribuição temporal</h2><div class="grid2">
  <div class="painel"><h3>Por hora do dia</h3><p class="nota">Total de chamadas por hora de criação.</p><div id="chart-hora" class="chart"></div></div>
  <div class="painel"><h3>Por dia da semana</h3><p class="nota">Segunda a sexta; fim de semana sem registos.</p><div id="chart-dia-semana" class="chart"></div></div>
</div></section>
<section class="bloco"><div class="painel"><h3>Hora × dia da semana</h3><p class="nota">Intensidade de chamadas; combinações sem registo aparecem vazias.</p><div id="chart-heatmap" class="chart alta"></div></div></section>
<section class="bloco"><div class="grid2">
  <div class="painel"><h3>Por mês</h3><p class="nota">Julho está parcial (até 03-07).</p><div id="chart-mes" class="chart"></div></div>
  <div class="painel"><h3>Top 10 dias</h3><div class="tabela-wrap" style="padding:10px"><table><thead><tr><th>Data</th><th class="num">Chamadas</th></tr></thead><tbody id="tabela-top-dias"></tbody></table></div></div>
</div></section>
''' + CONC),
      'agentes': page('Profissionais e carga','agentes', '''
    <div class="page-head"><div><h1>Profissionais e carga</h1><div class="sub">Identificação por número mecanográfico (dígitos do email do agente).</div></div></div>
''' + KPI + '''
<section class="bloco"><h2>Carga de chamadas</h2><div class="painel"><h3>Chamadas por profissional</h3><p class="nota">Barra com fechadas e em curso/outras. "(sem número)" = 300 registos sem agente.</p><div id="chart-agente" class="chart alta"></div></div></section>
<section class="bloco"><div class="painel"><h3>Desempenho por mecanográfico</h3><p class="nota">Mediana e P90 em minutos. Denominador por agente na coluna n.</p><div class="tabela-wrap" style="padding:10px"><table><thead><tr><th>Mecanográfico</th><th class="num">n</th><th class="num">Fechadas</th><th class="num">%</th><th class="num">Mediana min</th><th class="num">P90 min</th><th class="num">Máx min</th><th class="num">Dias ativos</th><th>Hora pico</th></tr></thead><tbody id="tabela-agentes"></tbody></table></div></div></section>
''' + CONC),
      'tempos': page('Tempos de resolução','tempos', '''
    <div class="page-head"><div><h1>Tempos de resolução</h1><div class="sub">Intervalo entre Criação e Momento Estado, em minutos.</div></div></div>
''' + KPI + '''
<section class="bloco"><h2>Perfil dos tempos</h2><div class="grid2">
  <div class="painel"><h3>Distribuição das durações</h3><p class="nota">Classes em minutos; a última inclui valores acima de 120 min.</p><div id="chart-duracoes" class="chart"></div></div>
  <div class="painel"><h3>Percentis</h3><p class="nota">P50, P75, P90, P95 e P99 sobre 9 156 resoluções.</p><div id="chart-percentis" class="chart"></div></div>
</div></section>
<section class="bloco"><div class="grid2">
  <div class="painel"><h3>Por categoria</h3><p class="nota">Mediana e P90 por categoria de chamada.</p><div id="chart-tempos-cat" class="chart"></div></div>
  <div class="painel"><h3>Por profissional</h3><p class="nota">Mediana e P90 por mecanográfico; escala logarítmica por causa da cauda.</p><div id="chart-tempos-ag" class="chart"></div></div>
</div></section>
''' + CONC),
      'utentes': page('Utentes e recorrência','utentes', '''
    <div class="page-head"><div><h1>Utentes e recorrência</h1><div class="sub">Agregados anónimos — nenhum número de utente é apresentado.</div></div></div>
''' + KPI + '''
<section class="bloco"><h2>Recorrência agregada</h2><div class="grid2">
  <div class="painel"><h3>Callbacks por utente</h3><p class="nota">Número de registos por utente (agregado); sem identificação individual.</p><div id="chart-recorrencia" class="chart"></div></div>
  <div class="painel"><h3>Leitura</h3><div id="utentes-leitura"></div></div>
</div></section>
''' + CONC),
      'qualidade': page('Qualidade e anomalias','qualidade', '''
    <div class="page-head"><div><h1>Qualidade e anomalias</h1><div class="sub">O que o export não regista, o que está incompleto e o que é atípico.</div></div></div>
''' + KPI + '''
<section class="bloco"><h2>Registos incompletos</h2><div class="painel"><h3>Campos com valores em falta</h3><p class="nota">Contagem de nulos por coluna sobre 9 156 registos válidos.</p><div id="chart-nulos" class="chart"></div></div></section>
<section class="bloco"><div class="grid2">
  <div class="painel"><h3>Indicadores de qualidade</h3><div class="tabela-wrap" style="padding:10px"><table><thead><tr><th>Indicador</th><th class="num">Valor</th></tr></thead><tbody id="tabela-qualidade"></tbody></table></div></div>
  <div class="painel"><h3>Nota metodológica</h3><div id="qualidade-nota"></div></div>
</div></section>
''' + CONC),
    }


def relatorio_html(payload):
    """Página de relatório optimizada para impressão / Guardar como PDF."""
    d = payload
    k = d['kpis']
    est = d['distribuicoes']['estado']['contagem']
    cat = d['distribuicoes']['categoria']['contagem']
    total = k['registos']
    ag = d['por_agente']
    u = d['utentes']
    an = d['anomalias']
    res = d['tempos']['resolucao_momento_estado_minutos']['todos']

    # Conclusões: todas as 35, agrupadas por página
    titulos = {
        'index':'Resumo executivo','procura':'Procura e padrão temporal','agentes':'Profissionais e carga',
        'tempos':'Tempos de resolução','utentes':'Utentes e recorrência','qualidade':'Qualidade e anomalias'
    }
    conc = ''
    for sec, tit in titulos.items():
        itens = d['conclusoes'].get(sec, [])
        conc += f'<h3>{esc(tit)}</h3>'
        for tipo, texto, fonte in itens:
            conc += f'<p class="conclusao"><b>[{esc(tipo)}]</b> {texto} <span style="color:#526A78">({esc(fonte)})</span></p>'

    rows_ag = ''
    for mec, a in sorted(ag.items(), key=lambda kv: -kv[1].get('n_chamadas',0)):
        r = a.get('tempo_resolucao_min', {})
        rows_ag += (f'<tr><td><b>{esc(mec)}</b></td><td class="num">{fmt(a.get("n_chamadas",0))}</td>'
                    f'<td class="num">{fmt(a.get("n_fechadas",0))}</td><td class="num">{a.get("taxa_fechamento_pct",0):.1f}%</td>'
                    f'<td class="num">{r.get("mediana",0):.1f}</td><td class="num">{r.get("p90",0):.1f}</td>'
                    f'<td class="num">{fmt(r.get("max",0))}</td><td class="num">{a.get("dias_ativos","")}</td></tr>')

    rows_cat = ''.join(f'<tr><td>{esc(c if c else "(vazio)")}</td><td class="num">{fmt(n)}</td><td class="num">{pct(n,total)}</td></tr>'
                       for c,n in sorted(cat.items(), key=lambda kv:-kv[1]))
    rows_mes = ''.join(f'<tr><td>{esc(m)}</td><td class="num">{fmt(n)}</td></tr>'
                       for m,n in sorted(d['temporal']['por_mes'].items()))
    dist = u['distribuicao_numero_de_callbacks_por_utente']
    rows_rec = ''.join(f'<tr><td class="num">{esc(n)}</td><td class="num">{fmt(v)}</td></tr>'
                       for n,v in sorted(dist.items(), key=lambda kv:int(kv[0])))

    nulos = an['nulos_por_coluna']
    rows_nulos = ''.join(f'<tr><td>{esc(c)}</td><td class="num">{fmt(v)}</td><td class="num">{pct(v,total)}</td></tr>'
                         for c,v in sorted(nulos.items(), key=lambda kv:-kv[1]))

    return f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relatório de callbacks SARA — USF Ramalde</title>
<link rel="stylesheet" href="assets/style.css">
<script defer src="assets/vendor/plotly-cartesian.min.js"></script>
<script defer src="assets/dados.js"></script>
<script defer src="assets/relatorio.js"></script>
</head>
<body class="relatorio" data-page="relatorio">
<div id="gate" style="position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;background:rgba(244,248,251,.96);backdrop-filter:blur(8px);padding:24px;font-family:'Avenir Next','Segoe UI',Arial,sans-serif">
  <form id="gate-form" style="width:min(100%,420px);background:#fff;border:1px solid #d6e2eb;border-radius:16px;padding:28px;box-shadow:0 8px 30px rgba(22,50,74,.08)">
    <div style="font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#6c8293;margin-bottom:8px">Acesso reservado</div>
    <h2 style="margin:0 0 8px;font-size:28px;line-height:1.1;letter-spacing:-.02em;color:#16324a">USF Ramalde</h2>
    <p style="margin:0 0 20px;font-size:14px;color:#4d6477;line-height:1.6">Introduza a palavra-passe para aceder ao dashboard.</p>
    <label style="display:block;font-size:13px;font-weight:650;color:#4d6477;margin-bottom:8px" for="gate-pw">Palavra-passe</label>
    <input id="gate-pw" type="password" autocomplete="current-password" style="width:100%;padding:12px 14px;border:1px solid #d6e2eb;border-radius:10px;font:inherit;color:#16324a;background:#f7fafc;margin-bottom:12px">
    <div id="gate-err" style="min-height:20px;font-size:13px;color:#b45309;margin-bottom:8px"></div>
    <button type="submit" style="width:100%;padding:12px 14px;border:0;border-radius:10px;background:#1b6b93;color:#fff;font:600 14px inherit;cursor:pointer">Entrar</button>
  </form>
</div>
<script>
(function(){{var k='sara-ramalde-auth',h='72bc7142d220543096d0e07a1a3fbc06c71fca77b98a905a9000c324e16462f7';
function ok(){{try{{return sessionStorage.getItem(k)==='1'}}catch(e){{return false}}}}
function hex(buf){{return Array.from(new Uint8Array(buf)).map(function(b){{return b.toString(16).padStart(2,'0')}}).join('')}}
async function hash(v){{if(window.crypto&&crypto.subtle){{var d=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v));return hex(d)}}var s=0;for(var i=0;i<v.length;i++){{s=((s<<5)-s)+v.charCodeAt(i);s|=0}}return String(s)}}
var g=document.getElementById('gate');if(ok()){{g.remove();return;}}
document.documentElement.style.overflow='hidden';
document.getElementById('gate-form').addEventListener('submit',async function(e){{e.preventDefault();
var v=document.getElementById('gate-pw').value,hh=await hash(v);
if(hh===h){{try{{sessionStorage.setItem(k,'1')}}catch(e){{}}document.documentElement.style.overflow='';g.remove();}}
else{{document.getElementById('gate-err').textContent='Palavra-passe incorreta.';document.getElementById('gate-pw').focus();}}
}});
}})();</script>
<div style="max-width:1000px;margin:auto;padding:26px 32px 60px">
  <button type="button" class="btn-imprimir" id="btn-imprimir">Guardar como PDF</button>
  <div class="capa">
    <h1>Callbacks da central SARA — USF Ramalde</h1>
    <div class="sub">Relatório analítico de {fmt(total)} registos de chamadas, entre 02-01 e 03-07-2026. Identificação dos profissionais pelo número mecanográfico (dígitos do email). Sem dados pessoais de utentes.</div>
    <div class="meta">Fonte: export SARA · 529 folhas · gerado em {esc(d["meta"].get("gerado_em",""))}</div>
  </div>

  <div class="kpi-rel">
    <div><div class="v">{fmt(total)}</div><div class="l">Chamadas registadas</div></div>
    <div><div class="v">{k["agentes"]}</div><div class="l">Profissionais identificados</div></div>
    <div><div class="v">{k["taxa_fechamento"]:.1f}%</div><div class="l">Chamadas fechadas</div></div>
    <div><div class="v">{k["mediana_resolucao"]:.1f} min</div><div class="l">Resolução mediana</div></div>
  </div>

  <section>
    <h2>1. Volume diário</h2>
    <p>Série de {fmt(total)} chamadas em 126 dias. Média de {d["temporal"]["media_por_dia"]:.1f} chamadas por dia; máximo de {d["temporal"]["max_por_dia"]}.</p>
    <div id="graf-rel-serie" class="chart"></div>
  </section>

  <section>
    <h2>2. Composição das chamadas</h2>
    <div id="graf-rel-cat" class="chart"></div>
    <table><thead><tr><th>Categoria</th><th class="num">n</th><th class="num">%</th></tr></thead><tbody>{rows_cat}</tbody></table>
    <h3>Estado</h3>
    <table><thead><tr><th>Estado</th><th class="num">n</th><th class="num">%</th></tr></thead><tbody>
      {''.join(f'<tr><td>{esc(s)}</td><td class="num">{fmt(n)}</td><td class="num">{pct(n,total)}</td></tr>' for s,n in est.items())}
    </tbody></table>
  </section>

  <section>
    <h2>3. Padrão temporal</h2>
    <div id="graf-rel-hora" class="chart"></div>
    <h3>Chamadas por mês</h3>
    <table><thead><tr><th>Mês</th><th class="num">Chamadas</th></tr></thead><tbody>{rows_mes}</tbody></table>
  </section>

  <section>
    <h2>4. Profissionais e carga</h2>
    <div id="graf-rel-ag" class="chart"></div>
    <table><thead><tr><th>Mecanográfico</th><th class="num">n</th><th class="num">Fechadas</th><th class="num">%</th><th class="num">Mediana min</th><th class="num">P90 min</th><th class="num">Máx min</th><th class="num">Dias ativos</th></tr></thead><tbody>{rows_ag}</tbody></table>
  </section>

  <section>
    <h2>5. Tempos de resolução</h2>
    <p>Mediana {res["mediana"]:.1f} min; média {res["media"]:.1f} min; P90 {res["p90"]:.1f} min; P95 {res["p95"]:.1f} min; máximo {fmt(res["max"])} min. Chamadas acima de 1 hora: {fmt(an["chamadas_mais_de_1h"])}; acima de 2 horas: {fmt(an["chamadas_mais_de_2h"])}.</p>
    <div id="graf-rel-dur" class="chart"></div>
  </section>

  <section>
    <h2>6. Utentes e recorrência</h2>
    <p>{fmt(u["utentes_unicos"])} utentes únicos; {u["taxa_recorrencia_pct"]:.1f}% com mais de uma chamada. {fmt(u["casos_numero_callback_diferente_numero_utente"])} registos com Nº Callback diferente de Nº Utente. Valores agregados, sem identificação individual.</p>
    <table><thead><tr><th>Callbacks por utente</th><th class="num">Utentes</th></tr></thead><tbody>{rows_rec}</tbody></table>
  </section>

  <section>
    <h2>7. Qualidade dos dados</h2>
    <table><thead><tr><th>Campo</th><th class="num">Nulos</th><th class="num">%</th></tr></thead><tbody>{rows_nulos}</tbody></table>
    <p>Resoluções em dia diferente: {fmt(an["resolucao_em_dia_diferente"])}. Interaction IDs duplicados: {fmt(an["interaction_ids_duplicados"])}. Estados "unsuccessful": {fmt(est.get("ccsp.callbackStatus.unsuccessful",0))}.</p>
  </section>

  <section>
    <h2>8. Conclusões consolidadas</h2>
    <p>Todas as conclusões do site, com a classificação Facto / Inferência / Hipótese / Lacuna.</p>
    {conc}
  </section>

  <div class="nota-rodape">Documento gerado automaticamente a partir do export SARA. Denominador: {fmt(total)} registos válidos. Nenhum número de utente, email completo ou Interaction ID é apresentado.</div>
</div>
</body>
</html>
'''


def write_dados(payload, out):
    js = 'window.SARA = ' + json.dumps(payload, ensure_ascii=False, separators=(',',':')) + ';\n'
    (out/'assets'/'dados.js').write_text(js, encoding='utf-8')
    (out/'assets'/'dados.json').write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding='utf-8')


def write_pages(payload, out):
    for name, content in PAGES().items():
        (out/f'{name}.html').write_text(content, encoding='utf-8')
    (out/'relatorio.html').write_text(relatorio_html(payload), encoding='utf-8')


def main():
    d = ler_resultados()
    payload = build_payload(d)
    write_dados(payload, BASE)
    write_pages(payload, BASE)
    print(f'OK: {payload["meta"]["registos_validos"]} registos, {len(PAGES())+1} páginas, {sum(len(v) for v in payload["conclusoes"].values())} conclusões')


if __name__ == '__main__':
    main()
