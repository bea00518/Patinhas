-- =====================================================================
-- PATINHAS - Script 03: consultas dos requisitos RF04 a RF10
-- Valores entre aspas nos filtros são exemplos.
-- =====================================================================

-- RF04 - Animais disponíveis
SELECT id_animal, nome, especie, idade_aproximada, sexo, descricao, situacao
  FROM animal
 WHERE situacao = 'Disponível'
 ORDER BY nome;

-- RF05 - Histórico de adoções
SELECT ad.id_adocao, a.nome AS animal, r.nome_completo AS responsavel, ad.data_adocao
  FROM adocao ad
  JOIN animal a      ON a.id_animal = ad.id_animal
  JOIN responsavel r ON r.id_responsavel = ad.id_responsavel
 ORDER BY ad.data_adocao, ad.id_adocao;

-- RF06 - Animais por espécie
SELECT id_animal, nome, idade_aproximada, sexo, situacao
  FROM animal
 WHERE especie = 'Gato'
 ORDER BY nome;

-- RF07 - Animais adotados, com a data da adoção
SELECT a.id_animal, a.nome, a.especie, a.sexo, a.situacao, ad.data_adocao
  FROM animal a
  JOIN adocao ad ON ad.id_animal = a.id_animal
 WHERE a.situacao = 'Adotado'
 ORDER BY ad.data_adocao;

-- RF08 - Adoções de um responsável
SELECT r.id_responsavel, r.nome_completo, a.id_animal, a.nome AS animal, ad.data_adocao
  FROM responsavel r
  JOIN adocao ad ON ad.id_responsavel = r.id_responsavel
  JOIN animal a  ON a.id_animal = ad.id_animal
 WHERE r.id_responsavel = 1
 ORDER BY ad.data_adocao;

-- RF09 - Quantidade de animais por situação (inclui situação com zero animais)
SELECT s.situacao, COUNT(a.id_animal) AS quantidade
  FROM (VALUES ('Disponível'), ('Adotado')) AS s(situacao)
  LEFT JOIN animal a ON a.situacao = s.situacao
 GROUP BY s.situacao
 ORDER BY s.situacao;

-- RF10 - Adoções em um período (datas-limite incluídas)
SELECT ad.id_adocao, a.nome AS animal, r.nome_completo AS responsavel, ad.data_adocao
  FROM adocao ad
  JOIN animal a      ON a.id_animal = ad.id_animal
  JOIN responsavel r ON r.id_responsavel = ad.id_responsavel
 WHERE ad.data_adocao BETWEEN DATE '2026-04-01' AND DATE '2026-09-30'
 ORDER BY ad.data_adocao;
