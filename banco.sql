
CREATE TABLE categorias (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL
);

CREATE TABLE receitas (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    tempo_preparo INTEGER NOT NULL,
    porcoes INTEGER NOT NULL,
    dificuldade VARCHAR(20) NOT NULL,
    categoria_id INTEGER REFERENCES categorias(id)
);