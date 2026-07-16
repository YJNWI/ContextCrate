# Migración de AIChatArchive a ContextCrate

ContextCrate 0.2.0 conserva el motor de AIChatArchive, pero cambia el nombre del proyecto, paquete
y comando principal para evitar confusiones con otros productos.

## Compatibilidad temporal

Durante la transición siguen funcionando:

```bash
aichatarchive
python -m aichatarchive
```

Ambos muestran un aviso y ejecutan ContextCrate. El comando recomendado es:

```bash
contextcrate
```

## Renombrar el repositorio

```bash
gh repo rename -R YJNWI/AIChatArchive ContextCrate --yes
git remote set-url origin https://github.com/YJNWI/ContextCrate.git
```

GitHub redirige normalmente los enlaces, clones, fetch y push del nombre anterior, pero conviene
actualizar el remoto local. No reutilices después el nombre antiguo del repositorio porque rompería
la redirección.

## Renombrar la carpeta local

Hazlo desde la carpeta superior:

```bash
cd ~/Downloads
mv AIChatArchive ContextCrate
cd ContextCrate
```
