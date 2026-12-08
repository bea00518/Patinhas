-- =====================================================================
-- PATINHAS - Script 02: povoamento (execute depois do 01_schema.sql)
-- Todos os animais entram como 'Disponível'; a situação 'Adotado' é
-- aplicada pelo gatilho ao registrar as adoções (RN07).
-- =====================================================================

BEGIN;

INSERT INTO animal (id_animal, nome, especie, idade_aproximada, sexo, descricao, situacao) VALUES
 (1,  'Thor',    'Cachorro', 3, 'M', 'Porte grande, muito brincalhão e dócil com crianças.',          'Disponível'),
 (2,  'Mel',     'Gato',     2, 'F', 'Pelagem caramelo, calma e carinhosa.',                           'Disponível'),
 (3,  'Bolinha', 'Cachorro', 5, 'M', 'Porte pequeno, vacinado e castrado.',                            'Disponível'),
 (4,  'Luna',    'Gato',     1, 'F', 'Gata preta e ágil, convive bem com outros gatos.',               'Disponível'),
 (5,  'Pretinha','Cachorro', 4, 'F', 'Porte médio, resgatada de rua, muito obediente.',                'Disponível'),
 (6,  'Mingau',  'Gato',     6, 'M', 'Pelagem branca, tranquilo, prefere ambientes silenciosos.',      'Disponível'),
 (7,  'Rex',     'Cachorro', 7, 'M', 'Idoso, ótimo para quem busca um companheiro calmo.',             'Disponível'),
 (8,  'Nina',    'Cachorro', 0, 'F', 'Filhote de poucos meses, ainda em fase de vacinação.',           'Disponível'),
 (9,  'Tigre',   'Gato',     3, 'M', 'Pelagem rajada, independente e curioso.',                        'Disponível'),
 (10, 'Pipoca',  'Cachorro', 2, 'F', 'Porte pequeno, energética, precisa de espaço para correr.',      'Disponível'),
 (11, 'Sol',     'Gato',     1, 'F', NULL,                                                             'Disponível'),
 (12, 'Fred',    'Coelho',   2, 'M', 'Manso, acostumado ao manuseio.',                                 'Disponível');

INSERT INTO responsavel (id_responsavel, nome_completo, telefone, email) VALUES
 (1, 'Maria Eduarda Lima',      '(88) 99101-2201', 'maria.lima@example.com'),
 (2, 'João Pedro Albuquerque',  '(88) 99202-3302', 'joao.albuquerque@example.com'),
 (3, 'Ana Clara Ferreira',      '(88) 99303-4403', NULL),
 (4, 'Carlos Henrique Souza',   '(85) 99404-5504', 'carlos.souza@example.com'),
 (5, 'Fernanda Rocha Martins',  '(88) 99505-6605', 'fernanda.martins@example.com'),
 (6, 'Lucas Gabriel Nogueira',  '(88) 99606-7706', NULL);

-- O gatilho valida a disponibilidade e muda a situação do animal para 'Adotado'
INSERT INTO adocao (id_adocao, id_animal, id_responsavel, data_adocao) VALUES
 (1, 1, 1, '2026-03-10'),
 (2, 2, 2, '2026-04-22'),
 (3, 3, 1, '2026-06-05'),
 (4, 5, 3, '2026-08-14'),
 (5, 8, 4, '2026-10-30');

-- Ajusta as sequências, pois os identificadores foram informados manualmente
SELECT setval(pg_get_serial_sequence('animal',      'id_animal'),      (SELECT MAX(id_animal)      FROM animal));
SELECT setval(pg_get_serial_sequence('responsavel', 'id_responsavel'), (SELECT MAX(id_responsavel) FROM responsavel));
SELECT setval(pg_get_serial_sequence('adocao',      'id_adocao'),      (SELECT MAX(id_adocao)      FROM adocao));

COMMIT;
