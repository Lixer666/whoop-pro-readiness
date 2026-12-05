/**
 * Ultra-robust Whoop Pure Canvas Engine
 * Self-healing, resilient, supports dual-axis, bar hypnograms, line charts, retina scaling.
 */
(function(window) {
    function PureWhoopChart(canvas, config) {
        if (!canvas) return;
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.config = config || {};
        this.render = this.render.bind(this);

        this.render();
        setTimeout(this.render, 50);
        setTimeout(this.render, 200);
        setTimeout(this.render, 600);

        const self = this;
        window.addEventListener('resize', function() {
            self.render();
        });
    }

    PureWhoopChart.prototype.render = function() {
        const canvas = this.canvas;
        const ctx = this.ctx;
        if (!canvas || !ctx) return;

        const rect = canvas.getBoundingClientRect();
        const parent = canvas.parentElement;
        let w = rect.width > 30 ? rect.width : (parent ? parent.clientWidth : 340);
        let h = rect.height > 30 ? rect.height : 170;
        if (!w || w < 50) w = 340;
        if (!h || h < 50) h = 170;

        const dpr = window.devicePixelRatio || 1;
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        ctx.clearRect(0, 0, w, h);

        const padLeft = 36;
        const padRight = 36;
        const padTop = 18;
        const padBottom = 26;
        const plotW = Math.max(10, w - padLeft - padRight);
        const plotH = Math.max(10, h - padTop - padBottom);

        const cfg = this.config;
        const data = cfg.data || {};
        const labels = data.labels || [];
        const datasets = data.datasets || [];

        if (datasets.length === 0 || labels.length === 0) {
            ctx.fillStyle = '#64748b';
            ctx.font = '12px monospace';
            ctx.textAlign = 'center';
            ctx.fillText('Синхронізація даних...', w / 2, h / 2);
            return;
        }

        // Draw horizontal grid lines
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
        ctx.lineWidth = 1;
        for (let i = 0; i <= 4; i++) {
            const y = padTop + (plotH / 4) * i;
            ctx.beginPath();
            ctx.moveTo(padLeft, y);
            ctx.lineTo(w - padRight, y);
            ctx.stroke();
        }

        // Bottom baseline
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.12)';
        ctx.beginPath();
        ctx.moveTo(padLeft, padTop + plotH);
        ctx.lineTo(w - padRight, padTop + plotH);
        ctx.stroke();

        // X-axis timestamps
        ctx.fillStyle = '#64748b';
        ctx.font = '10px monospace';
        ctx.textAlign = 'center';
        const numLabels = labels.length;
        const step = Math.max(1, Math.floor(numLabels / 5));
        for (let i = 0; i < numLabels; i += step) {
            const x = padLeft + (i / (numLabels - 1 || 1)) * plotW;
            ctx.fillText(labels[i], x, h - 8);
        }
        if ((numLabels - 1) % step !== 0) {
            ctx.fillText(labels[numLabels - 1], padLeft + plotW, h - 8);
        }

        // Draw each dataset
        datasets.forEach(function(ds) {
            const vals = ds.data || [];
            if (vals.length === 0) return;

            let minV = ds.min;
            let maxV = ds.max;
            if (minV === undefined) {
                minV = vals[0];
                for (let k = 1; k < vals.length; k++) if (vals[k] < minV) minV = vals[k];
            }
            if (maxV === undefined) {
                maxV = vals[0];
                for (let k = 1; k < vals.length; k++) if (vals[k] > maxV) maxV = vals[k];
            }
            if (minV === maxV) { minV -= 1; maxV += 1; }
            const range = maxV - minV;

            const isBar = ds.type === 'bar' || cfg.type === 'bar';
            const color = ds.borderColor || ds.backgroundColor || '#34d399';

            if (isBar) {
                const barW = Math.max(2, (plotW / vals.length) * 0.95);
                const bgColors = Array.isArray(ds.backgroundColor) ? ds.backgroundColor : null;

                for (let i = 0; i < vals.length; i++) {
                    const normH = Math.max(2, ((vals[i] - minV) / range) * plotH);
                    const x = padLeft + (i / (vals.length - 1 || 1)) * plotW - barW / 2;
                    const y = padTop + plotH - normH;

                    ctx.fillStyle = bgColors ? (bgColors[i] || color) : color;
                    ctx.fillRect(x, y, barW, normH);
                }
            } else {
                ctx.save();
                ctx.beginPath();
                for (let i = 0; i < vals.length; i++) {
                    const normY = padTop + plotH - ((vals[i] - minV) / range) * plotH;
                    const x = padLeft + (i / (vals.length - 1 || 1)) * plotW;
                    if (i === 0) ctx.moveTo(x, normY);
                    else ctx.lineTo(x, normY);
                }
                ctx.strokeStyle = color;
                ctx.lineWidth = ds.borderWidth || 2;
                ctx.stroke();

                if (ds.fill) {
                    ctx.lineTo(padLeft + plotW, padTop + plotH);
                    ctx.lineTo(padLeft, padTop + plotH);
                    ctx.closePath();
                    ctx.fillStyle = ds.backgroundColor || 'rgba(52, 211, 153, 0.08)';
                    ctx.fill();
                }
                ctx.restore();
            }
        });
    };

    window.Chart = function(ctxOrCanvas, config) {
        const canvas = (ctxOrCanvas && ctxOrCanvas.canvas) ? ctxOrCanvas.canvas : ctxOrCanvas;
        return new PureWhoopChart(canvas, config);
    };
})(window);
