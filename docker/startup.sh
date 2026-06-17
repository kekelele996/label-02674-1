#!/bin/bash

# Excel Splitter Startup Script
# Creates necessary directories and starts services

echo "=========================================="
echo "   Excel Splitter - Starting Up..."
echo "=========================================="

# Create runtime directories
mkdir -p /var/log/supervisor
mkdir -p /root/.fluxbox

# Print startup information
echo ""
echo "[INFO] Display: $DISPLAY"
echo "[INFO] Resolution: $VNC_RESOLUTION"
echo "[INFO] Color Depth: $VNC_COL_DEPTH"
echo "[INFO] Locale: ${LANG:-unset}"
echo ""

# Keep user/custom fluxbox config, only append missing CJK font keys.
if [ ! -f /root/.fluxbox/init ]; then
    touch /root/.fluxbox/init
fi

for setting in \
    "session.screen0.window.font: Noto Sans CJK SC-10" \
    "session.screen0.menu.title.font: Noto Sans CJK SC-10" \
    "session.screen0.menu.frame.font: Noto Sans CJK SC-10" \
    "session.screen0.toolbar.clock.font: Noto Sans CJK SC-10" \
    "session.screen0.toolbar.workspace.font: Noto Sans CJK SC-10" \
    "session.screen0.iconbar.focused.font: Noto Sans CJK SC-9" \
    "session.screen0.iconbar.unfocused.font: Noto Sans CJK SC-9" \
    "session.screen0.toolbar.iconbar.focused.font: Noto Sans CJK SC-9" \
    "session.screen0.toolbar.iconbar.unfocused.font: Noto Sans CJK SC-9"; do
    key="${setting%%:*}"
    if ! awk -F: -v k="$key" '$1==k{found=1} END{exit !found}' /root/.fluxbox/init; then
        echo "$setting" >> /root/.fluxbox/init
    fi
done

echo "=========================================="
echo "   Startup Success!"
echo "   Access URL: http://localhost:6080"
echo "=========================================="
echo ""

# Start supervisor (manages all services)
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf
