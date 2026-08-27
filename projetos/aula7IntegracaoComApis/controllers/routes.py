#Importando o render template
# ele serve como o motor para renderizar as paginas

from flask import render_template, request, redirect, url_for, flash, session
#import do markupsafe
from markupsafe import Markup
#importandoo model game e o SQLAlchemy
from models.database import Game,db,Console,Usuario

import urllib.request #permite enviar requisiç~çoes para uma url

import json #converte dados de dicionario para json e vice versa

#importando berkzeug
from werkzeug.security import generate_password_hash,check_password_hash
def init_app(app):
    
    @app.before_request# isto é uma função middleware que é executada entre a requisição e a resposta
    def check_auth():
        rotasPermitidas = ['home', 'login', 'cadastro','static']
        if request.endpoint in rotasPermitidas:
            return
        if 'usuario_id' not in session:
            return redirect(url_for('login'))
        
    #simulando um banco de dados
    listaGames = [{"titulo": "CS-GO", "ano": 2012, "categoria" : "fps online"}]

#criando a rota p do website (importante!)
    @app.route('/')# a rota principal, ponto zero, onde tudo começa

    # def funciona para poder criar funções
    def home():
        return render_template("index.html")

    @app.route('/games')
    def games():
        # criando variaveis q passam infos de jogo
        titulo = "Hades"
        ano = 2019
        categoria = "Roguelike" 
        #isto pode ser chamado de dicionario ou objeto
        jogo = {'Título': 'Hades', 'Ano': 2019, 'Categoria':'roguelike'}
        #isto é um objeteto, ele assossia as chaves(nomes dos valoress) aos valore
        #
        jogadores = ["Henri", "Herick","Kafka","Zahir","Mafalda"]

        return render_template("games.html",
        #enviando as vars para a pag html
        titulo = titulo,
        ano = ano,
        categoria = categoria,
        jogadores = jogadores,
        jogo = jogo)

    @app.route('/consoles')
    def consoles():
        consoles = ["Nintendo switch", "playstation", "Xbox", "Superblai","Pc"]
        return render_template("consoles.html",
                            consoles=consoles)
    #rota da pagina de cadastro
    @app.route('/cadgames', methods = ["GET","POST"])
    def cadgames():
        # se o metodo da requisição for post
        if request.method == 'POST':
            listaGames.append({
                'titulo': request.form.get('titulo'),
                'ano': request.form.get('ano'),
                'categoria': request.form.get('categoria')})
            return redirect(url_for('cadgames'))
            #recebendo os dados do forulario
        return render_template('cadgames.html',
                               listaGames = listaGames)
    # o arroba faz com que a rota 0 chame a função home
    
    
    
    @app.route("/estoque-jogos", methods=['GET','POST'])
    @app.route("/estoque-jogo/delete/<int:id>")
    def estoque_jogos(id=None):
        if id:
            game = Game.query.get(id)
            
            db.session.delete(game)
            db.session.commit()
            return redirect(url_for('estoque_jogos'))
                #verifincando o tipo da requisião
        if request.method == 'POST':
            #coletando os dados do form
            dados_form = request.form.to_dict()
            newGame = Game(
                dados_form['titulo'],
                dados_form['ano'],
                dados_form['categoria'],
                dados_form['plataforma'],
                dados_form['preco'],
                dados_form['quantidade'],
            )
            #faz uma alteração no banco
            db.session.add(newGame)
            #salva a alteração
            db.session.commit()
            #recarregando a pagina cm as alterações
            return redirect(url_for('estoque_jogos'))
            #selecionando todos os jogos do banco
            #select * from games

        games = Game.query.all()
        return render_template('estoque-jogos.html', games = games)
    
    @app.route('/editar-jogos/<int:id>', methods=['GET','POST'],)
    def editar_jogos(id):
        #buscando no banco
        game = Game.query.get(id)
        #verificando se é post
        if request.method == 'POST':
            dados_form = request.form.to_dict()
            game.titulo = dados_form['titulo']
            game.ano = dados_form['ano']
            game.categoria = dados_form['categoria']
            game.plataforma = dados_form['plataforma']
            game.preco = dados_form['preco']
            game.quantidade = dados_form['quantidade']
            db.session.commit()
            return redirect(url_for('estoque_jogos'))
        return render_template('editar-jogos.html',game=game)
    
    @app.route("/estoque-consoles", methods=['GET','POST'])
    @app.route("/estoque-consoles/delete/<int:id>")
    def estoque_consoles(id=None):
        if id:
            console = Console.query.get(id)
            
            db.session.delete(console)
            db.session.commit()
            return redirect(url_for('estoque_consoles'))
        if request.method == 'POST':
            #coletando os dados do form
            dados_form = request.form.to_dict()
            newConsole = Console(
                dados_form['nome'],
                dados_form['ano'],
                dados_form['fabricante'],
                dados_form['preco'],
                dados_form['quantidade'],
            )
            db.session.add(newConsole)
            db.session.commit()
            return redirect(url_for('estoque_consoles'))
        consoles = Console.query.all()
        return render_template('/estoque-consoles.html', consoles = consoles)
    
    
    
    
    
    @app.route('/cadastro', methods=['GET','POST'])
    def cadastro():
        
        #verificando o tipo da requisição
        if request.method == "POST":
            email = request.form['email']
            senha = request.form['senha']
            
            #vendo se o usuario existe    
            usuario = Usuario.query.filter_by(email=email).first()
            if usuario:
                msg = Markup("Usuario já cadastrado. Faça o <a href='/login'>Login</a>")
                flash(msg,'danger')
                return redirect(url_for('cadastro'))
            
            
            #gerando o hash da senha, criptografia
            senhaCriptografada = generate_password_hash(senha,method='scrypt')
            novoUsuario = Usuario(email=email, senha=senhaCriptografada)
            
            db.session.add(novoUsuario)
            db.session.commit()
            
            
            #mensagem de sucesso 
            msgCad = Markup("Usuario criado com sucesso. Faça o <a href='/login'>Login</a>")
            flash(msgCad,'succses')
            
            return redirect(url_for('cadastro'))
        return render_template('cadastro.html')
    
    
    
    
    
    @app.route('/login',methods=['GET','POST'])
    def login():
        
        if request.method == "POST":
            
            email = request.form['email']
            senha = request.form['senha']
            usuario = Usuario.query.filter_by(email=email).first()
            
            if usuario:
                
                if check_password_hash(usuario.senha,senha):
                    
                    session['usuario_id'] = usuario.id
                    session['usuario_email'] = usuario.email
                    msgLogin = "Você foi autenticado com sucesso! Bem vindo!"
                    flash(msgLogin,'success')
                    
                    return redirect(url_for('home'))
                else:
                    
                    flash('Falha no login verifique os dados e tente novamente','danger')
                    return redirect(url_for('login'))
            else:
                
                flash('O usuario informado não existe','danger')
                return redirect(url_for('login'))
            
        return render_template('login.html')
    
    @app.route('/logout', methods=['GET','POST'])
    def logout():
        session.clear()
        return redirect(url_for('home'))
    
    
    #rota de consumo da api
    
    @app.route('/apigames', methods=['GET','POST'])
    @app.route('/apigames/<int:id>', methods=['GET','POST'])
    def apigames(id=None):
        
        urlAPI= 'https://www.freetogame.com/api/games'
        
        resposta = urllib.request.urlopen(urlAPI)
        
        dados = resposta.read()
        
        listaJogos = json.loads(dados)
        if id:
            jogoInfo = []
            for jogo in listaJogos:
                if jogo['id'] == id:
                    jogoInfo = jogo
                    break # interrompe o for
            if jogoInfo:
                return render_template('gameinfo.html', jogoInfo=jogoInfo)
            else:
                return f'o jogo com A ID{id} não foi encontrado'
        else:
        
            return render_template('apigames.html', listaJogos = listaJogos)
        
            
            