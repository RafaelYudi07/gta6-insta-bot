from gta6bot.faq import FAQ


def test_faq_ignora_entradas_nao_preenchidas():
    faq = FAQ.load("data/faq.yaml")
    assert all(not e["resposta"].startswith("ATUALIZE") for e in faq.entries)


def test_faq_busca_mais_relevante():
    faq = FAQ([{"pergunta": "Onde se passa o jogo?", "resposta": "Leonida"},
               {"pergunta": "É oficial?", "resposta": "Não"}])
    assert faq.top("onde o jogo se passa", k=1)[0]["resposta"] == "Leonida"
