#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pruebas de conversación y fuentes externas para Analicer Bot v2.1.1
"""

import sys
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from analicer_core.services.knowledge_service import CryptoKnowledge

ck = CryptoKnowledge()

print("=== FUENTES HABILITADAS ===")
print(ck.list_sources())

print("\n=== CONVERSACIÓN: ¿Qué es Bitcoin? ===")
print(ck.get_conversation_response("¿Qué es Bitcoin?")[:900])

print("\n=== BUSQUEDA EXTERNA: staking ===")
res = ck.search_crypto_general("staking")
print("success:", res.get("success"))
print("type:", res.get("type"))
print((res.get("summary") or "")[:900])

print("\n=== BUSQUEDA EXTERNA: DeFi ===")
res2 = ck.search_crypto_general("DeFi criptomonedas")
print("success:", res2.get("success"))
print("type:", res2.get("type"))
print((res2.get("summary") or "")[:900])
