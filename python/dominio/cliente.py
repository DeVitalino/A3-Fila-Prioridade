class Cliente:
    def __init__(self, id_cliente, senha, categoria, tipo_servico, minuto_chegada, idade):
        self.id_cliente = id_cliente
        self.senha = senha
        self.categoria = categoria
        self.tipo_servico = tipo_servico
        self.minuto_chegada = minuto_chegada
        self.idade = idade
        self.pontuacao_inicial = categoria.pontuacao_inicial
        self.pontuacao_atual = categoria.pontuacao_inicial
        self.alerta_sla_emitido = False
        self.starvation_detectado = False

    def espera(self, minuto_atual):
        """Retorna o tempo de espera em minutos."""
        return minuto_atual - self.minuto_chegada

    def calcular_pontuacao(self, minuto_atual):
        """
        Calcula a pontuação atual baseada no aging.
        
        Fórmula: pontuacao_atual = pontuacao_inicial × 1,6^n
        Onde n = quantidade de períodos completos de 20 minutos
        
        EXCEÇÃO: NIVEL_4 (80+ anos) mantém prioridade absoluta.
        """
        from dominio.categoria import Categoria
        
        # Nível 4 sempre tem prioridade absoluta
        if self.categoria == Categoria.NIVEL_4:
            return float('-inf')
        
        # Calcular períodos completos de 20 minutos
        espera = self.espera(minuto_atual)
        periodos = espera // 20
        
        # Aplicar multiplicador 1.6 por período
        self.pontuacao_atual = self.pontuacao_inicial * (1.6 ** periodos)
        return self.pontuacao_atual

    def chave(self):
        """
        Chave de ordenação para o heap (min-heap).
        
        Para min-heap funcionar corretamente:
        - Menor valor = maior prioridade
        - NIVEL_4 tem valor -inf (sempre primeiro)
        - Outros níveis: negativo da pontuação (quanto maior a pontuação, menor o valor)
        
        A inversão (-pontuacao_atual) é intencional:
        - Aging aumenta pontuacao_atual (1 → 1.6 → 2.56)
        - Negativo: -1 → -1.6 → -2.56 (valores decrescentes)
        - Min-heap: -2.56 < -1.6 < -1 (correto!)
        
        Desempate: ordem de chegada (id_cliente menor = chegou primeiro)
        """
        from dominio.categoria import Categoria
        
        if self.categoria == Categoria.NIVEL_4:
            return (float('-inf'), self.id_cliente)
        
        return (-self.pontuacao_atual, self.id_cliente)

    def __repr__(self):
        return f"Cliente({self.senha}, {self.categoria.nome_curto}, {self.idade}a, pont={self.pontuacao_atual:.2f})"
