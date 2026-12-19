% Plot S11 dari file .s1p (GHz, format RI) tanpa RF Toolbox.
% Jalankan dari folder matlab/
files = {'../results/patch_2g4/patch_run1.s1p', '../results/patch_2g4/patch_run2.s1p'};
nama  = {'Iterasi 1', 'Iterasi 2'};

figure; hold on; grid on;
for k = 1:numel(files)
    fid = fopen(files{k});
    assert(fid > 0, 'File tidak ditemukan: %s', files{k});
    fgetl(fid); fgetl(fid);                 % lewati komentar dan baris opsi
    d = fscanf(fid, '%f', [3 Inf])';
    fclose(fid);
    s11 = 20*log10(abs(d(:,2) + 1i*d(:,3)));
    plot(d(:,1), s11, 'LineWidth', 1.5);
    [m, i] = min(s11);
    fprintf('%s: %.4f GHz, %.1f dB\n', nama{k}, d(i,1), m);
end
plot([1.8 3], [-10 -10], 'k--');
xlabel('Frekuensi (GHz)'); ylabel('S_{11} (dB)');
legend([nama, {'-10 dB'}], 'Location', 'southwest');
