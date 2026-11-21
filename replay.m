% Regenerate the 50 plotted study-level values of Figure 4 (SROC plot) of Niu and Feng, "Meta-analysis
% of the predictive value of critical care echocardiography for weaning outcomes in patients with
% VA-ECMO-assisted cardiogenic shock", Frontiers in Medicine 13 (2026), https://doi.org/10.3389/fmed.2026.1835564,
% from MATLAB's rng(123); randn().  Runs in MATLAB and in GNU Octave.
%
% The published values are the dot positions read from the article PDF by extract_figure_points.py (the
% CSV next to this file, in axis units).  Draws 0-13 (LVEF specificity), 14-27 (LVEF sensitivity),
% 28-38 (LVOT-VTI specificity) and 39-49 (LVOT-VTI sensitivity) are consecutive; the x axis is
% 1 - Specificity.  TOL = 1e-5 axis units (a PDF dot position has no printed digits).
%
% MATLAB: rng(123); randn is MATLAB's own.  Octave's randn is a different algorithm, so there the same
% Mersenne Twister state (mt19937_seed123_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

TOL = 1e-5;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(50, 'mt19937_seed123_state.txt');
else
  rng(123);
  z = randn(50, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB rng(123): 0.7643 -0.6050 -1.0350 0.2014)\n', z(1:4));

spec1 = 0.68 + 0.08 * z(1:14);   sens1 = 0.78 + 0.07 * z(15:28);
spec2 = 0.74 + 0.07 * z(29:39);  sens2 = 0.82 + 0.06 * z(40:50);
gx = [1 - spec1; 1 - spec2];
gy = [sens1; sens2];

f = dir('Frontiers-in-Medicine-2026-*-echo-weaning-sroc-dots.csv');
fid = fopen(f(1).name);
C = textscan(fid, '%s%s%s%f%f%f%f%f%f', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
dots = strcmp(C{2}, 'dot');
series = C{3}(dots);
px = C{8}(dots);
py = C{9}(dots);
% the CSV lists the 14 LVEF dots, then the 11 LVOT-VTI dots, in drawing order
assert(numel(px) == 25 && all(strcmp(series(1:14), 'LVEF')) && all(strcmp(series(15:25), 'LVOT-VTI')));
dx = px - gx;
dy = py - gy;
ok = sum(abs(dx) <= TOL) + sum(abs(dy) <= TOL);
printf('largest |published - generated| = %.2e axis units\n', max(abs([dx; dy])));
printf('\n%d of %d plotted Figure 4 values within %g axis units of MATLAB rng(123) randn() draws\n', ok, 50, TOL);
