import os
import subprocess
import webbrowser
import psutil
from config.permissions import permissions

try:
    import pynvml
    pynvml.nvmlInit()
    HAS_NVML = True
except Exception:
    HAS_NVML = False


def get_system_stats() -> dict:
    """Retorna uso atual de CPU, memória RAM, disco e GPU (se NVIDIA disponível)."""
    cpu_percent = psutil.cpu_percent(interval=0.4)
    mem = psutil.virtual_memory()
    stats = {
        "cpu_percent": cpu_percent,
        "ram_used_gb": round(mem.used / (1024**3), 2),
        "ram_total_gb": round(mem.total / (1024**3), 2),
        "ram_percent": mem.percent,
        "gpu": None,
    }

    if HAS_NVML:
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            stats["gpu"] = {
                "name": pynvml.nvmlDeviceGetName(handle),
                "utilization_percent": util.gpu,
                "temperature_c": temp,
                "vram_used_gb": round(mem_info.used / (1024**3), 2),
                "vram_total_gb": round(mem_info.total / (1024**3), 2),
            }
        except Exception:
            pass
    return stats


def list_heavy_processes(limit: int = 8) -> list[dict]:
    """Lista os processos que mais consomem CPU ou memória RAM no momento."""
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
        try:
            info = p.info
            ram_mb = round((info["memory_info"].rss if info["memory_info"] else 0) / (1024**2), 1)
            procs.append({
                "pid": info["pid"],
                "name": info["name"],
                "cpu_percent": info["cpu_percent"] or 0.0,
                "ram_mb": ram_mb,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    procs.sort(key=lambda x: (x["ram_mb"], x["cpu_percent"]), reverse=True)
    return procs[:limit]


def terminate_process(pid: int, process_name: str) -> str:
    """Encerra um processo pelo PID após verificar proteção do sistema e confirmar com o usuário."""
    if permissions.is_process_protected(process_name):
        return f"Bloqueado: '{process_name}' é um processo crítico do Windows."

    approved = permissions.request_confirmation(f"Encerrar processo '{process_name}' (PID {pid})?")
    if not approved:
        return "Ação cancelada pelo usuário."

    try:
        proc = psutil.Process(pid)
        proc.terminate()
        proc.wait(timeout=3)
        return f"Processo '{process_name}' (PID {pid}) encerrado com sucesso."
    except Exception as e:
        return f"Erro ao encerrar processo: {e}"


def launch_app_or_url(target: str) -> str:
    """Abre um aplicativo local, jogo via protocolo (ex: steam://rungameid/730) ou URL."""
    target = target.strip()
    if target.startswith(("http://", "https://", "steam://", "com.epicgames.launcher://")):
        webbrowser.open(target)
        return f"Aberto via protocolo/URL: {target}"

    if os.path.exists(target):
        subprocess.Popen([target], shell=False)
        return f"Aplicativo iniciado: {target}"

    return f"Alvo não encontrado ou protocolo inválido: {target}"