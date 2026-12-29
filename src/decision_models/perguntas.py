"""Perguntas sobre um atendimento ao cliente, as mesmas do notebook 02 (usadas nos notebooks 07 e 08)."""

PERGUNTAS = {
    "reembolso": {"type": "noul", "instructions": "O cliente está pedindo reembolso?"},
    "equipe": {"type": "choice", "instructions": "Qual equipe deve tratar este atendimento?",
               "criteria": {"financeiro": "Cobranças, reembolsos e notas fiscais",
                            "logistica": "Entregas e encomendas",
                            "suporte_tecnico": "Falhas no app ou no site"}},
    "urgencia": {"type": "score", "instructions": "Qual a urgência deste chamado?",
                 "criteria": ["baixa", "média", "alta"]},
}
