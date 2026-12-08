"""Patinhas - Sistema de cadastro e adoção de animais.
Interface web em Panel integrada ao PostgreSQL existente.
"""
import os
from datetime import date

import pandas as pd
import panel as pn
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

pn.extension("tabulator", sizing_mode="stretch_width")

# Configure a variável PATINHAS_DB_URL antes de iniciar a aplicação.
DB_URL = os.getenv("PATINHAS_DB_URL")

if not DB_URL:
    raise RuntimeError(
        "Configure a variável PATINHAS_DB_URL antes de iniciar a aplicação."
    )
engine = create_engine(DB_URL, pool_pre_ping=True)

# ---------- Identidade visual ----------
VERDE = "#244B3C"
VERDE_CLARO = "#E8F0E8"
AREIA = "#F7F4EC"
CINZA = "#647067"

CSS = """
:host { font-family: Inter, Arial, sans-serif; }
.pat-header { background: linear-gradient(120deg,#183D32,#356B50); color:#fff;
  padding:24px 28px; border-radius:16px; margin-bottom:18px; }
.pat-header h1 { margin:0; font-size:30px; color:#fff; }
.pat-header p { margin:6px 0 0; color:#E5EFE8; }
.pat-card { background:#fff; border:1px solid #E5E9E3; border-radius:14px;
  padding:17px 19px; min-height:92px; }
.pat-label { color:#68756C; font-size:13px; }
.pat-value { color:#244B3C; font-size:30px; font-weight:700; margin-top:5px; }
.pat-section { color:#244B3C; font-weight:700; font-size:19px; margin:8px 0 12px; }
"""
pn.config.raw_css.append(CSS)


def consultar(sql, params=None):
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def executar(sql, params=None, returning=False):
    with engine.begin() as conn:
        result = conn.execute(text(sql), params or {})
        return result.scalar() if returning else result.rowcount


def mensagem_erro(exc):
    original = getattr(exc, "orig", exc)
    codigo = getattr(original, "pgcode", None)
    diag = getattr(original, "diag", None)
    restricao = getattr(diag, "constraint_name", "")
    if codigo == "23502":
        return "Preencha todos os campos obrigatórios."
    if codigo == "23503":
        return "Operação não permitida: existe um registro relacionado a este cadastro."
    if codigo == "23505":
        return "Este registro já existe ou viola uma regra de unicidade."
    if codigo == "23514":
        return "Um dos valores informados não atende às regras do banco de dados."
    if codigo == "P0001":
        return str(original).splitlines()[0].replace("ERROR:", "").strip()
    return f"Não foi possível concluir a operação. Detalhe: {str(original).splitlines()[0]}"


def carregar_contagens():
    return consultar("""
        SELECT
          (SELECT COUNT(*) FROM animal) AS total_animais,
          (SELECT COUNT(*) FROM animal WHERE situacao='Disponível') AS disponiveis,
          (SELECT COUNT(*) FROM animal WHERE situacao='Adotado') AS adotados,
          (SELECT COUNT(*) FROM responsavel) AS responsaveis,
          (SELECT COUNT(*) FROM adocao) AS total_adocoes
    """).iloc[0]


def cabecalho(titulo, subtitulo):
    return pn.pane.HTML(
        f'<div class="pat-header"><h1>🐾 {titulo}</h1><p>{subtitulo}</p></div>',
        sizing_mode="stretch_width",
    )


def cartao(rotulo, valor, emoji):
    return pn.pane.HTML(
        f'<div class="pat-card"><div class="pat-label">{emoji} {rotulo}</div>'
        f'<div class="pat-value">{valor}</div></div>',
        sizing_mode="stretch_width",
    )


def alerta(texto, tipo="info"):
    return pn.pane.Alert(texto, alert_type=tipo, sizing_mode="stretch_width")


# ============================== INÍCIO ==============================
def pagina_inicio():
    itens = [cabecalho("Patinhas", "Sistema de cadastro, gerenciamento e adoção de animais")]
    try:
        c = carregar_contagens()
        itens.append(pn.Row(
            cartao("Animais cadastrados", int(c.total_animais), "🐾"),
            cartao("Disponíveis", int(c.disponiveis), "🟢"),
            cartao("Adotados", int(c.adotados), "❤️"),
            cartao("Responsáveis", int(c.responsaveis), "👥"),
            sizing_mode="stretch_width",
        ))
        recentes = consultar("""
            SELECT a.nome AS animal, a.especie, r.nome_completo AS responsavel,
                   ad.data_adocao AS data
              FROM adocao ad
              JOIN animal a ON a.id_animal=ad.id_animal
              JOIN responsavel r ON r.id_responsavel=ad.id_responsavel
             ORDER BY ad.data_adocao DESC, ad.id_adocao DESC LIMIT 5
        """)
        itens += [pn.pane.Markdown("### Últimas adoções"),
                  pn.widgets.Tabulator(recentes, disabled=True, show_index=False,
                                        height=240, sizing_mode="stretch_width")]
        itens.append(alerta(f"O banco possui {int(c.total_adocoes)} adoção(ões) registrada(s).", "success"))
    except SQLAlchemyError as exc:
        itens.append(alerta("Não foi possível acessar o banco. Confira o PostgreSQL e a variável PATINHAS_DB_URL.\n\n" + mensagem_erro(exc), "danger"))
    return pn.Column(*itens, sizing_mode="stretch_width")


# ============================== ANIMAIS ==============================
def pagina_animais():
    titulo = cabecalho("Animais", "Cadastre, consulte, edite e filtre os animais")
    aviso = pn.pane.Alert("Preencha o formulário para cadastrar ou selecione uma linha para editar/excluir.", alert_type="info")
    nome = pn.widgets.TextInput(name="Nome *", placeholder="Ex.: Thor")
    especie = pn.widgets.TextInput(name="Espécie *", placeholder="Cachorro, Gato, Coelho...")
    idade = pn.widgets.IntInput(name="Idade aproximada (anos)", value=0, start=0, end=100, width=180)
    sexo = pn.widgets.Select(name="Sexo *", options={"Macho": "M", "Fêmea": "F"}, width=180)
    descricao = pn.widgets.TextAreaInput(name="Descrição", placeholder="Temperamento, porte, cuidados...", height=90)
    b_add = pn.widgets.Button(name="＋ Cadastrar animal", button_type="success")
    b_edit = pn.widgets.Button(name="Salvar alterações", button_type="primary")
    b_del = pn.widgets.Button(name="Excluir selecionado", button_type="danger")
    b_clear = pn.widgets.Button(name="Limpar", button_type="light")
    busca = pn.widgets.TextInput(name="Buscar por nome", placeholder="Digite o nome")
    filtro_especie = pn.widgets.Select(name="Espécie", options=["Todas", "Cachorro", "Gato", "Coelho", "Outro"], value="Todas")
    filtro_situacao = pn.widgets.Select(name="Situação", options=["Todas", "Disponível", "Adotado"], value="Todas")

    try:
        dados = consultar("SELECT id_animal, nome, especie, idade_aproximada, sexo, descricao, situacao FROM animal ORDER BY id_animal")
    except SQLAlchemyError as exc:
        return pn.Column(titulo, alerta(mensagem_erro(exc), "danger"))

    tabela = pn.widgets.Tabulator(dados, selectable=1, show_index=False, disabled=True,
                                  pagination="local", page_size=10, height=360,
                                  formatters={"situacao": {"type": "plaintext"}})

    def atualizar():
        nonlocal dados
        dados = consultar("SELECT id_animal, nome, especie, idade_aproximada, sexo, descricao, situacao FROM animal ORDER BY id_animal")
        filtrar()

    def filtrar(*_):
        df = dados.copy()
        if filtro_especie.value != "Todas":
            df = df[df.especie == filtro_especie.value]
        if filtro_situacao.value != "Todas":
            df = df[df.situacao == filtro_situacao.value]
        termo = (busca.value or "").strip()
        if termo:
            df = df[df.nome.str.contains(termo, case=False, na=False)]
        tabela.value = df.reset_index(drop=True)
        tabela.selection = []

    def limpar(*_):
        nome.value = ""
        especie.value = "Cachorro"
        idade.value = 0
        sexo.value = "M"
        descricao.value = ""
        tabela.selection = []

    def selecionou(event):
        if not event.new:
            return
        linha = tabela.value.iloc[event.new[0]]
        nome.value = linha.nome
        especie.value = linha.especie
        idade.value = int(linha.idade_aproximada or 0)
        sexo.value = linha.sexo
        descricao.value = linha.descricao or ""
        if linha.situacao == "Adotado":
            aviso.object = "Este animal já foi adotado. Os dados cadastrais podem ser editados, mas a situação é controlada pelo registro de adoção."
            aviso.alert_type = "warning"
        else:
            aviso.object = "Animal selecionado. Edite os dados ou exclua se não houver adoção registrada."
            aviso.alert_type = "info"

    def validar():
        if not nome.value.strip():
            aviso.object, aviso.alert_type = "Informe o nome do animal.", "warning"
            return False
        return True

    def inserir(_):
        if not validar(): return
        try:
            executar("""INSERT INTO animal(nome, especie, idade_aproximada, sexo, descricao)
                       VALUES (:nome,:especie,:idade,:sexo,:descricao)""",
                     {"nome": nome.value.strip(), "especie": especie.value,
                      "idade": idade.value, "sexo": sexo.value,
                      "descricao": descricao.value.strip() or None})
            atualizar(); limpar()
            aviso.object, aviso.alert_type = "Animal cadastrado com sucesso!", "success"
        except SQLAlchemyError as exc:
            aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"

    def id_selecionado():
        if not tabela.selection:
            aviso.object, aviso.alert_type = "Selecione um animal na tabela.", "warning"
            return None
        return int(tabela.value.iloc[tabela.selection[0]].id_animal)

    def editar(_):
        ident = id_selecionado()
        if ident is None or not validar(): return
        try:
            executar("""UPDATE animal SET nome=:nome, especie=:especie,
                       idade_aproximada=:idade, sexo=:sexo, descricao=:descricao
                       WHERE id_animal=:id""",
                     {"id": ident, "nome": nome.value.strip(), "especie": especie.value,
                      "idade": idade.value, "sexo": sexo.value,
                      "descricao": descricao.value.strip() or None})
            atualizar()
            aviso.object, aviso.alert_type = "Cadastro atualizado com sucesso!", "success"
        except SQLAlchemyError as exc:
            aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"

    def excluir(_):
        ident = id_selecionado()
        if ident is None: return
        try:
            executar("DELETE FROM animal WHERE id_animal=:id", {"id": ident})
            atualizar(); limpar()
            aviso.object, aviso.alert_type = "Animal excluído com sucesso.", "success"
        except SQLAlchemyError as exc:
            aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"

    tabela.param.watch(selecionou, "selection")
    for w in (busca, filtro_especie, filtro_situacao): w.param.watch(filtrar, "value")
    b_add.on_click(inserir); b_edit.on_click(editar); b_del.on_click(excluir); b_clear.on_click(limpar)

    formulario = pn.Card(
        pn.pane.Markdown("### Dados do animal"), nome, especie,
        pn.Row(idade, sexo), descricao,
        pn.Row(b_add, b_edit), pn.Row(b_del, b_clear),
        pn.pane.Markdown("*A situação é atualizada automaticamente ao registrar uma adoção."),
        title="Cadastro", collapsed=False, width=340,
    )
    listagem = pn.Card(pn.pane.Markdown("### Animais cadastrados"),
                       pn.Row(busca, filtro_especie, filtro_situacao), tabela,
                       title="Consulta", collapsed=False, sizing_mode="stretch_width")
    return pn.Column(titulo, aviso, pn.Row(formulario, listagem, sizing_mode="stretch_width"), sizing_mode="stretch_width")


# ============================ RESPONSÁVEIS ============================
def pagina_responsaveis():
    titulo = cabecalho("Responsáveis", "Gerencie os dados das pessoas que realizam adoções")
    aviso = pn.pane.Alert("Cadastre um responsável ou selecione um registro para editar.", alert_type="info")
    nome = pn.widgets.TextInput(name="Nome completo *")
    telefone = pn.widgets.TextInput(name="Telefone *", placeholder="(88) 99999-9999")
    email = pn.widgets.TextInput(name="E-mail", placeholder="nome@email.com")
    add = pn.widgets.Button(name="＋ Cadastrar", button_type="success")
    edit = pn.widgets.Button(name="Salvar alterações", button_type="primary")
    delete = pn.widgets.Button(name="Excluir", button_type="danger")
    clear = pn.widgets.Button(name="Limpar", button_type="light")
    busca = pn.widgets.TextInput(name="Buscar responsável", placeholder="Nome ou telefone")
    try:
        dados = consultar("SELECT id_responsavel, nome_completo, telefone, email FROM responsavel ORDER BY nome_completo")
    except SQLAlchemyError as exc:
        return pn.Column(titulo, alerta(mensagem_erro(exc), "danger"))
    tabela = pn.widgets.Tabulator(dados, selectable=1, disabled=True, show_index=False,
                                  pagination="local", page_size=10, height=390)

    def refresh():
        nonlocal dados
        dados = consultar("SELECT id_responsavel, nome_completo, telefone, email FROM responsavel ORDER BY nome_completo")
        filtrar()
    def filtrar(*_):
        df = dados.copy(); q = (busca.value or "").strip().lower()
        if q:
            df = df[df.apply(lambda r: q in str(r.nome_completo).lower() or q in str(r.telefone).lower(), axis=1)]
        tabela.value = df.reset_index(drop=True); tabela.selection = []
    def limpar(*_):
        nome.value = telefone.value = email.value = ""; tabela.selection = []
    def selecionou(event):
        if event.new:
            r = tabela.value.iloc[event.new[0]]
            nome.value, telefone.value, email.value = r.nome_completo, r.telefone, r.email or ""
    def id_sel():
        if not tabela.selection:
            aviso.object, aviso.alert_type = "Selecione um responsável na tabela.", "warning"; return None
        return int(tabela.value.iloc[tabela.selection[0]].id_responsavel)
    def dados_form():
        if not nome.value.strip() or not telefone.value.strip():
            aviso.object, aviso.alert_type = "Nome e telefone são obrigatórios.", "warning"; return None
        return {"nome": nome.value.strip(), "telefone": telefone.value.strip(), "email": email.value.strip() or None}
    def inserir(_):
        d = dados_form()
        if d is None: return
        try:
            executar("INSERT INTO responsavel(nome_completo,telefone,email) VALUES (:nome,:telefone,:email)", d)
            refresh(); limpar(); aviso.object, aviso.alert_type = "Responsável cadastrado!", "success"
        except SQLAlchemyError as exc: aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"
    def atualizar(_):
        ident, d = id_sel(), dados_form()
        if ident is None or d is None: return
        try:
            executar("UPDATE responsavel SET nome_completo=:nome, telefone=:telefone, email=:email WHERE id_responsavel=:id", {**d,"id":ident})
            refresh(); aviso.object, aviso.alert_type = "Responsável atualizado!", "success"
        except SQLAlchemyError as exc: aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"
    def excluir(_):
        ident = id_sel()
        if ident is None: return
        try:
            executar("DELETE FROM responsavel WHERE id_responsavel=:id", {"id":ident})
            refresh(); limpar(); aviso.object, aviso.alert_type = "Responsável excluído.", "success"
        except SQLAlchemyError as exc: aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"
    tabela.param.watch(selecionou,"selection"); busca.param.watch(filtrar,"value")
    add.on_click(inserir); edit.on_click(atualizar); delete.on_click(excluir); clear.on_click(limpar)
    form = pn.Card(nome, telefone, email, pn.Row(add,edit), pn.Row(delete,clear), title="Dados do responsável", collapsed=False, width=340)
    lista = pn.Card(busca, tabela, title="Responsáveis cadastrados", collapsed=False, sizing_mode="stretch_width")
    return pn.Column(titulo, aviso, pn.Row(form,lista,sizing_mode="stretch_width"), sizing_mode="stretch_width")


# ================================ ADOÇÕES ================================
def pagina_adocoes():
    titulo = cabecalho("Adoções", "Registre novas adoções e consulte o histórico")
    aviso = pn.pane.Alert("Selecione um animal disponível, um responsável e a data da adoção.", alert_type="info")
    try:
        animais = consultar("SELECT id_animal, nome, especie FROM animal WHERE situacao='Disponível' ORDER BY nome")
        responsaveis = consultar("SELECT id_responsavel, nome_completo FROM responsavel ORDER BY nome_completo")
        historico = consultar("""SELECT ad.id_adocao AS ID, a.nome AS animal, a.especie,
                              r.nome_completo AS responsavel, r.telefone, ad.data_adocao
                              FROM adocao ad JOIN animal a ON a.id_animal=ad.id_animal
                              JOIN responsavel r ON r.id_responsavel=ad.id_responsavel
                              ORDER BY ad.data_adocao DESC, ad.id_adocao DESC""")
    except SQLAlchemyError as exc:
        return pn.Column(titulo, alerta(mensagem_erro(exc), "danger"))
    if animais.empty:
        op_animais = {"Nenhum animal disponível": None}
    else:
        op_animais = {f"{r.nome} — {r.especie} (ID {r.id_animal})": int(r.id_animal) for r in animais.itertuples()}
    if responsaveis.empty:
        op_responsaveis = {"Cadastre um responsável primeiro": None}
    else:
        op_responsaveis = {f"{r.nome_completo} (ID {r.id_responsavel})": int(r.id_responsavel) for r in responsaveis.itertuples()}
    animal = pn.widgets.Select(name="Animal disponível *", options=op_animais)
    responsavel = pn.widgets.Select(name="Responsável *", options=op_responsaveis)
    data = pn.widgets.DatePicker(name="Data da adoção *", value=date.today())
    registrar = pn.widgets.Button(name="❤️ Registrar adoção", button_type="success", sizing_mode="stretch_width")
    tabela = pn.widgets.Tabulator(historico, disabled=True, show_index=False,
                                  pagination="local", page_size=10, height=350)
    def salvar(_):
        if animal.value is None or responsavel.value is None or data.value is None:
            aviso.object, aviso.alert_type = "É necessário ter animal disponível, responsável cadastrado e data.", "warning"; return
        try:
            executar("INSERT INTO adocao(id_animal,id_responsavel,data_adocao) VALUES (:animal,:responsavel,:data)",
                     {"animal":animal.value,"responsavel":responsavel.value,"data":data.value})
            aviso.object, aviso.alert_type = "Adoção registrada! O gatilho do banco atualizou a situação do animal para Adotado.", "success"
            # Atualiza o histórico e remove o animal que acabou de ser adotado da seleção.
            novo = consultar("""SELECT ad.id_adocao AS ID, a.nome AS animal, a.especie,
                              r.nome_completo AS responsavel, r.telefone, ad.data_adocao
                              FROM adocao ad JOIN animal a ON a.id_animal=ad.id_animal
                              JOIN responsavel r ON r.id_responsavel=ad.id_responsavel
                              ORDER BY ad.data_adocao DESC, ad.id_adocao DESC""")
            tabela.value = novo
            restantes = consultar("SELECT id_animal,nome,especie FROM animal WHERE situacao='Disponível' ORDER BY nome")
            animal.options = {f"{r.nome} — {r.especie} (ID {r.id_animal})":int(r.id_animal) for r in restantes.itertuples()} or {"Nenhum animal disponível":None}
            animal.value = next(iter(animal.options.values()))
        except SQLAlchemyError as exc:
            aviso.object, aviso.alert_type = mensagem_erro(exc), "danger"
    registrar.on_click(salvar)
    form = pn.Card(pn.pane.Markdown("### Nova adoção"), animal, responsavel, data, registrar,
                   pn.pane.Markdown("*A situação do animal muda automaticamente pelo gatilho do PostgreSQL."),
                   title="Registrar adoção", collapsed=False, width=390)
    lista = pn.Card(pn.pane.Markdown("### Histórico de adoções"), tabela,
                    title="Adoções registradas", collapsed=False, sizing_mode="stretch_width")
    return pn.Column(titulo, aviso, pn.Row(form,lista,sizing_mode="stretch_width"), sizing_mode="stretch_width")


# ============================== RELATÓRIOS ==============================
def pagina_relatorios():
    titulo = cabecalho("Relatórios", "Consulte indicadores e informações do banco de dados")
    aviso = pn.pane.Alert("Os relatórios são gerados diretamente a partir das tabelas do PostgreSQL.", alert_type="info")
    try:
        por_situacao = consultar("""SELECT situacao AS situação, COUNT(*) AS quantidade
                                   FROM animal GROUP BY situacao ORDER BY situacao""")
        por_especie = consultar("""SELECT especie, COUNT(*) AS quantidade
                                 FROM animal GROUP BY especie ORDER BY quantidade DESC, especie""")
        historico = consultar("""SELECT a.nome AS animal, a.especie,
                              r.nome_completo AS responsavel, ad.data_adocao
                              FROM adocao ad JOIN animal a ON a.id_animal=ad.id_animal
                              JOIN responsavel r ON r.id_responsavel=ad.id_responsavel
                              ORDER BY ad.data_adocao DESC""")
        por_responsavel = consultar("""SELECT r.nome_completo AS responsável, COUNT(ad.id_adocao) AS adoções
                                     FROM responsavel r LEFT JOIN adocao ad
                                     ON ad.id_responsavel=r.id_responsavel
                                     GROUP BY r.id_responsavel,r.nome_completo
                                     ORDER BY adoções DESC, responsável""")
        return pn.Column(titulo, aviso,
            pn.Row(pn.Card("### Animais por situação", pn.widgets.Tabulator(por_situacao, disabled=True, show_index=False), sizing_mode="stretch_width"),
                   pn.Card("### Animais por espécie", pn.widgets.Tabulator(por_especie, disabled=True, show_index=False), sizing_mode="stretch_width"),
                   sizing_mode="stretch_width"),
            pn.Card("### Adoções por responsável", pn.widgets.Tabulator(por_responsavel, disabled=True, show_index=False, height=260), sizing_mode="stretch_width"),
            pn.Card("### Histórico completo", pn.widgets.Tabulator(historico, disabled=True, show_index=False, pagination="local", page_size=10, height=340), sizing_mode="stretch_width"),
            sizing_mode="stretch_width")
    except SQLAlchemyError as exc:
        return pn.Column(titulo, alerta(mensagem_erro(exc), "danger"))


# ============================== NAVEGAÇÃO ==============================
menu = pn.widgets.RadioBoxGroup(
    name="Navegação", options=["Início", "Animais", "Responsáveis", "Adoções", "Relatórios"],
    value="Início", inline=False, sizing_mode="stretch_width",
)

PAGINAS = {
    "Início": pagina_inicio,
    "Animais": pagina_animais,
    "Responsáveis": pagina_responsaveis,
    "Adoções": pagina_adocoes,
    "Relatórios": pagina_relatorios,
}

conteudo = pn.Column(pagina_inicio(), sizing_mode="stretch_width")

def trocar_pagina(event):
    conteudo.objects = [PAGINAS[event.new]()]

menu.param.watch(trocar_pagina, "value")

sidebar = pn.Column(
    pn.pane.Markdown("# 🐾 Patinhas\n**Gestão e adoção animal**"),
    pn.layout.Divider(),
    pn.pane.Markdown("#### MENU"), menu,
    pn.Spacer(height=20),
    pn.pane.Markdown("<small>UFC Quixadá · Fundamentos de Bancos de Dados</small>"),
    width=245,
)

app = pn.template.FastListTemplate(
    title="Patinhas | Gestão de Adoções",
    sidebar=[sidebar],
    main=[conteudo],
    accent_base_color="#356B50",
    header_background="#183D32",
    main_max_width="1500px",
)
app.servable()
