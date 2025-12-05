#!/bin/bash
echo "=== Verifica File Sensibili ==="
echo ""
echo "1. File secrets.toml:"
if [ -f ".streamlit/secrets.toml" ]; then
    if grep -q "client_id.*881543219292" .streamlit/secrets.toml 2>/dev/null; then
        echo "   ⚠️  CONTIENE CREDENZIALI REALI"
    else
        echo "   ✅ OK (solo esempi)"
    fi
else
    echo "   ✅ File non presente"
fi

echo ""
echo "2. File JSON con credenziali:"
find . -name "client_secret*.json" -o -name "*credentials*.json" 2>/dev/null | while read f; do
    echo "   ⚠️  TROVATO: $f"
done

echo ""
echo "3. File token:"
find . -name "token*" -o -name "*.pickle" 2>/dev/null | grep -v ".venv" | while read f; do
    echo "   ⚠️  TROVATO: $f"
done

echo ""
echo "4. Verifica .gitignore:"
if grep -q "secrets.toml" .gitignore 2>/dev/null; then
    echo "   ✅ secrets.toml è in .gitignore"
else
    echo "   ❌ secrets.toml NON è in .gitignore"
fi

if grep -q "client_secret.*json" .gitignore 2>/dev/null; then
    echo "   ✅ client_secret*.json è in .gitignore"
else
    echo "   ❌ client_secret*.json NON è in .gitignore"
fi
