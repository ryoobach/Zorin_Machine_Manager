# Feedback

- 2026-12-16: Version 0.01 built successfully. SSH shutdown and WOL configuration were prepared; actual wake-from-powered-off behavior still needs a real test.
- 2026-12-16: Version 0.02 adds a circular borderless power window, a substantially larger central power icon, status text beneath it, and MAC-based local IP discovery.
- Version 0.02 network discovery depends on the Windows PC and Zorin host sharing the same local subnet. Confirm actual IP discovery, WOL wake, and SSH shutdown on the user's network.

- 2026-12-16: Version 0.03 halves the circular window diameter to 210px, removes the Korean title, aligns the power control and glyph to the window center, and reduces the icon scale.

- 2026-12-17: Version 0.07 replaces the wide labeled desktop button below the power window with a compact monitor-only icon immediately to the right of the power control; the window height is reduced to 210px. Clicking the monitor icon launches Windows Remote Desktop to the discovered Zorin IP (fallback 192.168.0.102) on port 3389.
