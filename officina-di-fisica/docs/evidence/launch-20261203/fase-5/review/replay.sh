#!/bin/sh
set -eu
suite=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
package=${1:?Indica il package officina-di-fisica da collaudare}
destination=${2:?Indica la directory delle nuove ricevute}
stage=${3:?Indica base, head o merge}
case "$stage" in
  base)
    node "$suite/prima.mjs" "$package" "$destination" base
    node "$suite/contratto.mjs" "$package" "$destination" base
    ;;
  head|merge)
    node "$suite/gesti.mjs" "$package" "$destination" "$stage"
    node "$suite/contratto.mjs" "$package" "$destination" "$stage"
    node "$suite/dopo-ricarica.mjs" "$package" "$destination" "$stage"
    node "$suite/dopo-ricarica.mjs" "$package" "$destination" "$stage" --storage-negato
    node "$suite/dopo-ricarica.mjs" "$package" "$destination" "$stage" --digest-negato
    node "$suite/rappresentazioni.mjs" "$package" "$destination" "$stage"
    node "$suite/mcp.mjs" "$package" "$destination" "$stage"
    python3 "$suite/ingressi.py" "$package" "$destination"
    PYTHONDONTWRITEBYTECODE=1 python3 "$suite/profilo.py" "$package" "$destination"
    python3 "$suite/carta.py" "$destination"
    ;;
  *) echo 'Lo stadio deve essere base, head o merge.' >&2; exit 2 ;;
esac
