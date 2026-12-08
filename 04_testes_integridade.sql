-- =====================================================================
-- PATINHAS - Script 04: testes de restrições (demonstração)
-- CADA comando abaixo DEVE FALHAR. Execute um por vez (ou use
-- \set ON_ERROR_STOP off no psql) e observe a mensagem de erro.
-- =====================================================================

-- RN08: idade negativa (CHECK)
INSERT INTO animal (nome, especie, idade_aproximada, sexo) VALUES ('Teste', 'Gato', -1, 'M');

-- Campo obrigatório ausente (NOT NULL)
INSERT INTO animal (nome, especie, sexo) VALUES (NULL, 'Gato', 'M');

-- Situação inválida (CHECK)
INSERT INTO animal (nome, especie, sexo, situacao) VALUES ('Teste', 'Gato', 'M', 'Perdido');

-- Identificador duplicado (PRIMARY KEY)
INSERT INTO animal (id_animal, nome, especie, sexo) VALUES (1, 'Duplicado', 'Gato', 'M');

-- RN06: adotar animal que já está 'Adotado' (gatilho)
INSERT INTO adocao (id_animal, id_responsavel, data_adocao) VALUES (1, 2, CURRENT_DATE);

-- RN05: responsável inexistente (FOREIGN KEY)
INSERT INTO adocao (id_animal, id_responsavel, data_adocao) VALUES (4, 999, CURRENT_DATE);

-- RN09: excluir animal com adoção registrada (ON DELETE RESTRICT)
DELETE FROM animal WHERE id_animal = 1;

-- RN10: excluir responsável com adoção registrada (ON DELETE RESTRICT)
DELETE FROM responsavel WHERE id_responsavel = 1;

-- Consistência: marcar como 'Adotado' sem adoção registrada (gatilho)
UPDATE animal SET situacao = 'Adotado' WHERE id_animal = 4;

-- Consistência: devolver a 'Disponível' um animal com adoção (gatilho)
UPDATE animal SET situacao = 'Disponível' WHERE id_animal = 1;
