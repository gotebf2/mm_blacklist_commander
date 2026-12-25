# -*- coding: utf-8 -*-
# mm_blacklist_commander.py - Versao 1.6
# ModManager - Blacklist de Commander
#
# Autor: SwitchGunner
# Desenvolvido com suporte de IA (Claude, da Anthropic)
#
# Regra:
#   Jogadores cadastrados em no_commanders.txt nao podem
#   permanecer no cargo de Commander.
#
#   Ao assumir o cargo, o jogador e imediatamente:
#     1. Morto via mm_admin_core.doKillPlayer (linha "Punished [...]")
#        (somente com killMode = 1)
#     2. Resignado (setTeam duplo - perde o cargo)
#     3. Avisado no HUD (WARNING)
#     4. Anunciado globalmente no chat
#
# Identificacao: PID e/ou Nick.
#
# A lista e carregada exclusivamente de:
#   ./mods/bf2/settings/no_commanders.txt
#
# O arquivo e relido automaticamente durante cada verificacao,
# permitindo adicionar ou remover jogadores sem reiniciar
# o servidor.
#
# Modulo independente. Nao interfere no mm_comdis.py.
#
# Sistema de notificacao identico ao mm_vehicle_kit_enforcer.py
# e mm_chopper_abuse.py.

import bf2
import host
import time
import mm_utils

from bf2.stats.constants import *


__version__ = 1.6

__required_modules__ = {
    'modmanager': 1.6
}

__supports_reload__ = True

__supported_games__ = {
    'bf2': True,
    'bf2142': True,
    'bfheroes': False,
    'bfp4f': True
}

__description__ = (
    "ModManager Blacklist Commander v%s" %
    __version__
)


configDefaults = {
    'checkInterval': 1.5,
    'resignCooldown': 3.0,

    # ATENCAO: o mm_admin_core NAO acompanha este modulo.
    # NOTE: mm_admin_core is NOT included with this module.
    #
    # 1 = mata via mm_admin_core e remove o cargo
    #     kill through mm_admin_core and remove the role
    # 0 = so remove o cargo (use se NAO tiver o mm_admin_core)
    #     only remove the role (use if you do NOT have it)
    'killMode': 1,

    # 1 = mostra cada passo no chat (diagnostico)
    # 0 = desligado
    'debug': 0,
}


# ==========================================
# ARQUIVO DA BLACKLIST
# ==========================================
#
# Caminho relativo ao diretorio principal do BF2.
#

BLACKLIST_FILE = (
    "./mods/bf2/settings/no_commanders.txt"
)


# ==========================================
# MENSAGENS
# ==========================================
#
# Padrao identico ao mm_vehicle_kit_enforcer.py.
#

MSG_WARN_HUD = (
    "You are on the list of blocked commanders. "
    "Commander removed."
)


MSG_ANNOUNCE_GLOBAL = (
    "%s removed from commander (blacklist)"
)


# ==========================================
# ESTADO GLOBAL
# ==========================================

playerData = {}


class BlacklistCommander(object):


    def __init__(self, modManager):

        self.mm = modManager
        self.__state = 0
        self.__config = {}
        self.monitorTimer = None

        # Evita reentrada: setTeam() dentro do resign
        # pode disparar ChangedCommander de novo.
        self.busy = False

        # Evita repetir o mesmo erro de leitura no log.
        self.loadErrorLogged = False

        # Ultimo erro de leitura do TXT ('' = ok).
        self.loadError = ""

        # Controle de repeticao do diagnostico.
        self.debugTimes = {}

        # Regras carregadas do arquivo externo.
        self.blacklist = []


    # ==========================================
    # NOTIFICACOES (PADRAO VEHICLE KIT ENFORCER)
    # ==========================================

    def _warn(self, player, msg):
        """
        Aviso privado no HUD do jogador.
        Padrao identico ao mm_vehicle_kit_enforcer._warn()
        """
        try:
            host.sgl_sendTextMessage(
                player.index,
                14,
                1,
                "\xa7C1001WARNING:\xa7C1001 " + msg,
                0
            )
        except:
            pass


    def _msg(self, msg):
        """
        Mensagem global no chat.
        Padrao identico ao mm_vehicle_kit_enforcer._msg()
        """
        try:
            mm_utils.msg_server(
                "\xa7C1001BlacklistCommander:\xa7C1001 " + msg
            )
        except:
            pass


    # ==========================================
    # DIAGNOSTICO
    # ==========================================

    def _debug(self, key, msg, interval=10):

        try:

            if not int(self.__config.get('debug', 0)):

                return


            now = time.time()


            if now - self.debugTimes.get(key, 0) < interval:

                return


            self.debugTimes[key] = now

            self._msg("[debug] " + msg)

        except:
            pass


    # ==========================================
    # LEITURA DO ARQUIVO EXTERNO
    # ==========================================
    #
    # Formato:
    #
    # PID    NICK
    #
    # Exemplo:
    #
    # 100000001	ExampleNick
    # 100000002	OtherNick
    #
    # Separador: TAB ou espaco (split() lida com ambos).
    # PID 0 ou vazio = usar somente Nick.
    # Nick vazio    = usar somente PID.
    # Linha com um unico campo nao numerico = Nick.
    # Escrever o Nick SEM a tag do cla.
    # Linhas iniciadas por # sao ignoradas.
    #

    def loadBlacklist(self):

        entries = []

        try:

            fileHandle = open(
                BLACKLIST_FILE,
                "r"
            )


            for rawLine in fileHandle:

                # Remove BOM (arquivo salvo como UTF-8 no Notepad).

                if rawLine.startswith("\xef\xbb\xbf"):

                    rawLine = rawLine[3:]


                line = rawLine.strip()


                # Ignora linhas vazias.

                if line == "":
                    continue


                # Ignora comentarios.

                if line.startswith("#"):
                    continue


                parts = line.split()


                # Precisa de pelo menos 1 campo.

                if len(parts) < 1:
                    continue


                pidText = parts[0].strip()

                nick = ""


                if len(parts) >= 2:

                    nick = parts[1].strip()


                try:

                    pid = int(pidText)

                except:

                    pid = 0


                    # Linha contendo somente o Nick.

                    if len(parts) == 1:

                        nick = pidText


                # Precisa possuir PID ou Nick.

                if pid <= 0 and nick == "":
                    continue


                entry = {

                    "pid": pid,
                    "nick": nick

                }


                entries.append(
                    entry
                )


            fileHandle.close()


            # Substitui completamente
            # as regras antigas.

            self.blacklist = entries
            self.loadErrorLogged = False
            self.loadError = ""


        except Exception, e:


            # Se ocorrer erro de leitura,
            # evita manter regras antigas.

            self.blacklist = []
            self.loadError = str(e)


            if not self.loadErrorLogged:

                self.loadErrorLogged = True

                try:

                    self.mm.error(
                        "blacklist_commander: falha ao ler %s: %s" %
                        (BLACKLIST_FILE, e)
                    )

                except:
                    pass


    # ==========================================
    # VALIDACAO DO PLAYER
    # ==========================================

    def isValidPlayer(self, player):

        try:

            return (

                player is not None and
                player.isValid()

            )

        except:

            return False


    # ==========================================
    # CHAVE UNICA DO PLAYER
    # ==========================================

    def getPlayerKey(self, player):

        try:

            pid = player.getProfileId()


            if pid and pid > 0:

                return (
                    "PID:%s" % pid
                )

        except:
            pass


        try:

            return (

                "NICK:%s" %
                player.getName().lower()

            )

        except:

            return (
                "INDEX:%s" %
                player.index
            )


    # ==========================================
    # VERIFICA CONFIGURACAO
    # ==========================================

    def matchesBlacklist(
        self,
        player,
        entry
    ):

        if not self.isValidPlayer(player):

            return False


        try:

            playerPID = (
                player.getProfileId()
            )

        except:

            playerPID = 0


        try:

            # getName() devolve "TAG Nick", ou " Nick"
            # (com espaco) quando nao ha tag.
            # O Nick e sempre a ultima parte.

            playerNick = (
                player.getName().split()[-1].lower()
            )

        except:

            playerNick = ""


        entryPID = entry.get(
            "pid",
            0
        )


        entryNick = entry.get(
            "nick",
            ""
        ).lower()


        # PID possui prioridade.

        if entryPID and entryPID > 0:

            if playerPID == entryPID:

                return True


        # Nick tambem pode identificar.

        if entryNick != "":

            if playerNick == entryNick:

                return True


        return False


    # ==========================================
    # ENCONTRA PLAYER NA BLACKLIST
    # ==========================================

    def isBlacklisted(self, player):

        for entry in self.blacklist:


            if self.matchesBlacklist(
                player,
                entry
            ):

                return True


        return False


    # ==========================================
    # COOLDOWN
    # ==========================================

    def getLastResign(self, player):

        key = self.getPlayerKey(
            player
        )


        if key not in playerData:

            return 0


        return playerData[key].get(

            'lastResign',
            0

        )


    def canResign(self, player):

        lastResign = self.getLastResign(
            player
        )


        if lastResign <= 0:

            return True


        return (

            time.time() - lastResign

        ) >= self.__config[
            'resignCooldown'
        ]


    # ==========================================
    # KILL VIA ADMIN CORE
    # ==========================================
    #
    # Padrao identico ao mm_vehicle_kit_enforcer._killViaAdmin()
    # e mm_chopper_abuse.executePunishment().
    #
    # Chama mm_admin_core.doKillPlayer() para que apareca
    # a linha "Punished [ Nick ] by [ modulo ]. Reason: [...]"
    # no chat global.
    #

    def _killViaAdmin(self, player, reason):

        try:

            self.mm.CallModule(
                'mm_admin_core'
            ).doKillPlayer(
                'blacklist_commander',
                [
                    # Objeto do jogador (igual ao mm_comdis):
                    # evita a busca por nome.
                    player,
                    reason
                ]
            )

            return True

        except:

            return False


    # ==========================================
    # KILL FALLBACK (DANO DIRETO)
    # ==========================================
    #
    # Se o Admin Core nao estiver carregado ou falhar,
    # aplica dano direto no soldado/veiculo.
    #

    def _killFallback(self, player):

        try:

            if not player.isAlive():

                return


            playerVehicle = getRootParent(
                player.getVehicle()
            )


            if (
                getVehicleType(
                    playerVehicle.templateName
                ) == VEHICLE_TYPE_SOLDIER
            ):

                # Jogador a pe: mata o soldado.

                playerVehicle.setDamage(
                    0
                )

            else:

                # Dentro de veiculo: dano ao veiculo.

                playerVehicle.setDamage(
                    0.01
                )


        except:

            try:

                player.getDefaultVehicle().setDamage(
                    0.0001
                )

            except:
                pass


    # ==========================================
    # RESIGN DO COMMANDER
    # ==========================================
    #
    # Fluxo:
    #   1. Mata via Admin Core (ou fallback)
    #   2. Resigna via setTeam duplo
    #   3. Warn no HUD
    #   4. Announce global no chat
    #

    def resignCommander(
        self,
        player
    ):

        if not self.isValidPlayer(player):

            return False


        try:


            if not player.isCommander():

                return False


            currentTeam = (
                player.getTeam()
            )


            if currentTeam not in [1, 2]:

                return False


            # ======================================
            # 1. REGISTRA O COOLDOWN (ANTES DE AGIR)
            # ======================================

            key = self.getPlayerKey(
                player
            )


            if key not in playerData:

                playerData[key] = {

                    'lastResign': time.time()

                }


            else:

                playerData[key]['lastResign'] = (
                    time.time()
                )


            # ======================================
            # 2. KILL VIA ADMIN CORE
            # ======================================

            killed = False


            if int(self.__config['killMode']):

                killed = self._killViaAdmin(
                    player,
                    "Commander Noob"
                )


                # Fallback: se Admin Core falhou, mata direto.

                if not killed:

                    self._killFallback(
                        player
                    )


            # ======================================
            # 3. RESIGN (TROCA DE TIME DUPLA)
            # ======================================

            if currentTeam == 2:

                player.setTeam(1)
                player.setTeam(2)

            else:

                player.setTeam(2)
                player.setTeam(1)


            # O setTeam duplo realmente tirou o cargo?

            if player.isCommander():

                self._debug(
                    "fail%s" % player.index,
                    "setTeam NAO removeu o cargo (kill admin=%s)" %
                    killed,
                    3
                )

                return False


            # ======================================
            # 4. WARN NO HUD (PRIVADO)
            # ======================================

            self._warn(
                player,
                MSG_WARN_HUD
            )


            # ======================================
            # 5. ANNOUNCE GLOBAL NO CHAT
            # ======================================

            self._msg(

                MSG_ANNOUNCE_GLOBAL %

                player.getName().strip()

            )


            return True


        except Exception, e:


            try:

                self._msg(
                    "ERRO resignCommander: %s" % e
                )

            except:
                pass


            return False


    # ==========================================
    # VERIFICACAO PRINCIPAL
    # ==========================================

    def checkCommanders(self, data=None):

        if self.__state != 1 or self.busy:

            return


        # finally: a trava e sempre liberada,
        # qualquer que seja o erro.

        self.busy = True

        try:

            self._checkCommanders()

        finally:

            self.busy = False


    def _checkCommanders(self):

        try:


            # ======================================
            # RECARREGA O TXT EM CADA VERIFICACAO
            # ======================================
            #
            # Isso permite adicionar ou remover
            # jogadores sem reiniciar o servidor.
            #
            # So le o disco quando ha algum Commander.
            #

            loaded = False


            players = (

                bf2.playerManager.getPlayers()

            )


            for player in players:


                if not self.isValidPlayer(player):

                    continue


                if player.getTeam() not in [1, 2]:

                    continue


                if not player.isCommander():

                    continue


                if not loaded:

                    self.loadBlacklist()
                    loaded = True


                listed = self.isBlacklisted(player)


                self._debug(
                    "cmd%s" % player.index,
                    "commander=%s pid=%s lista=%s bate=%s erro=%s" % (
                        player.getName().strip(),
                        player.getProfileId(),
                        len(self.blacklist),
                        listed,
                        self.loadError or "nao"
                    )
                )


                if not listed:

                    continue


                if not self.canResign(player):

                    continue


                self.resignCommander(
                    player
                )


        except Exception, e:


            try:

                self._msg(
                    "ERRO checkCommanders: %s" % e
                )

            except:
                pass


    # ==========================================
    # PLAYER SPAWN
    # ==========================================

    def onPlayerSpawn(self, player, vehicle):

        if self.__state != 1:

            return


        try:

            if player.getProfileId() > 0:

                self.loadBlacklist()

                self._debug(
                    "spawn",
                    "v%s ativo, lista=%s, erro=%s" % (
                        __version__,
                        len(self.blacklist),
                        self.loadError or "nao"
                    ),
                    30
                )

        except:
            pass


        try:

            self.checkCommanders(
                None
            )

        except:
            pass


    # ==========================================
    # CHANGED COMMANDER
    # ==========================================

    def onChangedCommander(
        self,
        team,
        oldCmd,
        newCmd
    ):

        if self.__state != 1:

            return


        try:

            self.checkCommanders(
                None
            )

        except:
            pass


    # ==========================================
    # PLAYER DISCONNECT
    # ==========================================

    def onPlayerDisconnect(self, player):

        try:


            if player:


                key = self.getPlayerKey(
                    player
                )


                if key in playerData:

                    del playerData[key]


        except:
            pass


    # ==========================================
    # GAME STATUS CHANGED
    # ==========================================

    def onGameStatusChanged(self, status):

        if self.__state != 1:

            return


        if status == bf2.GameStatus.EndGame:


            for key in playerData.keys():

                playerData[key]['lastResign'] = 0


    # ==========================================
    # INICIALIZACAO
    # ==========================================

    def init(self):

        self.__config = (

            self.mm.getModuleConfig(
                configDefaults
            )

        )


        if self.__state == 0:


            # Carrega inicialmente o arquivo
            # da blacklist.

            self.loadBlacklist()


            host.registerHandler(

                'PlayerSpawn',
                self.onPlayerSpawn,
                1

            )


            host.registerHandler(

                'ChangedCommander',
                self.onChangedCommander,
                1

            )


            host.registerHandler(

                'PlayerDisconnect',
                self.onPlayerDisconnect,

                1

            )


            host.registerGameStatusHandler(

                self.onGameStatusChanged

            )


            self.monitorTimer = bf2.Timer(

                self.checkCommanders,

                self.__config[
                    'checkInterval'
                ],

                1

            )


            # setRecurring recebe o intervalo em segundos.

            self.monitorTimer.setRecurring(

                self.__config[
                    'checkInterval'
                ]

            )


        self.__state = 1


        self._msg(
            "mm_blacklist_commander v%s carregado" %
            __version__
        )


    # ==========================================
    # DESLIGAMENTO
    # ==========================================

    def shutdown(self):

        global playerData


        try:

            host.unregisterHandler(

                'PlayerSpawn',
                self.onPlayerSpawn

            )

        except:
            pass


        try:

            host.unregisterHandler(

                'ChangedCommander',
                self.onChangedCommander

            )

        except:
            pass


        try:

            host.unregisterHandler(

                'PlayerDisconnect',
                self.onPlayerDisconnect

            )

        except:
            pass


        try:

            host.unregisterGameStatusHandler(

                self.onGameStatusChanged

            )

        except:
            pass


        try:

            if self.monitorTimer:

                self.monitorTimer.destroy()

        except:
            pass


        self.monitorTimer = None


        playerData.clear()


        self.__state = 2


# ==========================================
# CARREGAMENTO PELO MODMANAGER
# ==========================================

def mm_load(modManager):

    return BlacklistCommander(
        modManager
    )