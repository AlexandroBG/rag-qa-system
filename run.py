#!/usr/bin/env python3
"""
Script de ejecución y configuración para la aplicación RAG con Agentes
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Verificar que la versión de Python sea compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Se requiere Python 3.8 o superior")
        print(f"Versión actual: {version.major}.{version.minor}.{version.micro}")
        sys.exit(1)
    else:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")

def install_requirements():
    """Instalar dependencias"""
    print("📦 Instalando dependencias...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando dependencias: {e}")
        sys.exit(1)

def check_api_key():
    """Verificar si existe la API key en variables de entorno"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        print("✅ Google API Key encontrada en variables de entorno")
        return True
    else:
        print("⚠️  Google API Key no encontrada en variables de entorno")
        print("💡 Puedes configurarla en la aplicación o usar: export GOOGLE_API_KEY=tu_api_key")
        return False

def run_streamlit():
    """Ejecutar la aplicación Streamlit"""
    print("🚀 Iniciando aplicación Streamlit...")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])
    except KeyboardInterrupt:
        print("\n👋 Aplicación cerrada por el usuario")
    except Exception as e:
        print(f"❌ Error ejecutando Streamlit: {e}")

def main():
    """Función principal"""
    print("🤖 Iniciando RAG Q&A System with Agents")
    print("=" * 50)

    # Verificaciones
    check_python_version()

    # Preguntar si instalar dependencias
    install_deps = input("\n📦 ¿Instalar/actualizar dependencias? (y/n): ").lower().strip()
    if install_deps in ['y', 'yes', 'sí', 's']:
        install_requirements()

    # Verificar API key
    check_api_key()

    # Ejecutar aplicación
    print("\n" + "=" * 50)
    run_streamlit()

if __name__ == "__main__":
    main()
