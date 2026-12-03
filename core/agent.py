from google import genai
from google.genai import types
from config.settings import get_settings
from tools.system_tools import get_system_stats, list_heavy_processes, terminate_process, launch_app_or_url
from tools.file_tools import search_user_files, open_user_file
from tools.media_tools import control_windows_media, set_system_volume, play_spotify_query
from tools.obsidian_tools import read_obsidian_note, write_or_append_obsidian_note
from tools.calendar_tools import list_upcoming_events, create_calendar_event

ALL_TOOLS = [
    get_system_stats,
    list_heavy_processes,
    terminate_process,
    launch_app_or_url,
    search_user_files,
    open_user_file,
    control_windows_media,
    set_system_volume,
    play_spotify_query,
    read_obsidian_note,
    write_or_append_obsidian_note,
    list_upcoming_events,
    create_calendar_event,
]


class JarvisAgent:
    def __init__(self):
        self.reload()

    def reload(self):
        cfg = get_settings()
        self.model_name = cfg.gemini_model
        self.client = genai.Client(api_key=cfg.gemini_api_key) if cfg.gemini_api_key else None

        profile_context = read_obsidian_note("Perfil")
        if "não encontrada" in profile_context or "Erro" in profile_context:
            profile_context = "Sem nota de perfil configurada ainda."

        system_prompt = (
            "Você é um assistente pessoal de IA para Windows no estilo Jarvis, objetivo, "
            "natural e direto (respostas curtas ideais para leitura em voz alta).\n"
            "Use as ferramentas disponíveis sempre que o usuário pedir ações no sistema, "
            "arquivos, mídia, Obsidian ou agenda.\n"
            f"Contexto do usuário (Obsidian):\n{profile_context}"
        )

        self.config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=ALL_TOOLS,
            temperature=0.6,
        )
        self.chat = self.client.chats.create(model=self.model_name, config=self.config) if self.client else None

    def process_command(self, user_text: str) -> str:
        if not self.chat:
            return "Chave da API do Gemini não configurada. Abra as configurações na Ilha e insira sua GEMINI_API_KEY."
        try:
            response = self.chat.send_message(user_text)
            return response.text or "Comando executado."
        except Exception as e:
            return f"Erro ao processar comando no Gemini: {e}"