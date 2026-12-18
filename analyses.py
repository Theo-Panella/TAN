import json
from env import env_vars

class analyze():
    with open(env_vars.path_for_ficha,"r") as arquivo_da_ficha:
        data = arquivo_da_ficha.read()
        ficha = json.loads(data)
    
    def cria_ficha(objetos, item_mensagem):
        ficha = analyze.ficha
        try:
            if nome_ficha := objetos.get("ip") or objetos.get("rhost"):
                if (ficha.get(objetos.get("ip")) or ficha.get(objetos.get("rhost"))):
                        lista_de_patterns = ficha[nome_ficha]["patterns_encontrados"]
                        if lista_de_patterns.get(item_mensagem.get("nome_pattern")):
                            ficha[nome_ficha]["patterns_encontrados"][item_mensagem.get("nome_pattern")]["Ocorrencias"] += 1

                            if lista_de_usuarios := ficha[nome_ficha]["patterns_encontrados"][item_mensagem.get("nome_pattern")].get("Usuario_usado"):
                                if not objetos.get("user") in lista_de_usuarios and objetos.get("user") != None:
                                    ficha[nome_ficha]["patterns_encontrados"][item_mensagem.get("nome_pattern")]["Usuario_usado"].append(objetos.get("user"))
                            return
                        else:
                            ficha[nome_ficha]["patterns_encontrados"][item_mensagem.get("nome_pattern")] = {
                                "Servidor_acessado": objetos.get("host"),
                                "Usuario_usado": ["Null user for this operation"] if objetos.get("user") == None else [objetos.get("user")],
                                "Ocorrencias": 1
                                }
                            return
                               
                ficha[nome_ficha] = {
                    "patterns_encontrados": {
                        item_mensagem.get("nome_pattern"): {
                            "Servidor_acessado": objetos.get("host"),
                            "Usuario_usado": ["Null user for this operation"] if objetos.get("user") == None else [objetos.get("user")],
                            "Ocorrencias": 1
                            }
                        }
                    }

        except Exception as error:
            print(error)

    def catch_each_log(batch_log):
        batch_decoded = batch_log.decode("utf8")
        batch_json_loaded = json.loads(batch_decoded)
        for item_message in batch_json_loaded:
            analyze.cria_ficha(item_message["campos"], item_message)
        with open(env_vars.path_for_ficha,"w") as arquivo_da_ficha: 
                json.dump(analyze.ficha, arquivo_da_ficha, indent=4, ensure_ascii=False)