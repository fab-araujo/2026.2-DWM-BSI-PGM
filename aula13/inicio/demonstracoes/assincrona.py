"""Demonstração do encontro 13: o que uma espera assíncrona muda.

Três "chamadas de rede" de 1 segundo cada, feitas uma depois da outra e feitas juntas.
Rode com:  python demonstracoes/assincrona.py
"""
import asyncio
import time


async def chamar(nome):
    await asyncio.sleep(1)  # no lugar de uma chamada de rede: a espera não prende o programa
    return nome


async def em_fila():
    return [await chamar(n) for n in ("catalogo", "pontos", "produtores")]


async def juntas():
    return await asyncio.gather(chamar("catalogo"), chamar("pontos"), chamar("produtores"))


for titulo, funcao in (("uma depois da outra", em_fila), ("todas juntas", juntas)):
    inicio = time.perf_counter()
    asyncio.run(funcao())
    print(f"{titulo}: {time.perf_counter() - inicio:.1f} s")
