% Regenerate the plotted y positions of the Cluster A points of Fig. 5j in Ibanez Alcala et al.,
% "RECORD, a high-throughput, customizable system that unveils behavioral strategies leveraged by
% rodents during foraging-like decision-making", Communications Biology 7 (2024),
% https://doi.org/10.1038/s42003-024-06489-8, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
% Marker k (k = 0 .. 101, in drawing order; row k+1 of the CSV) is compared with draw 740 + k
% (0-based) of z = randn(842, 1) after rng('default'): y_pdf = A + B*z, rounded to 0.001.
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there
% the Mersenne Twister state in mt19937_seed5489_state.txt is loaded into zig_randn_from_state.m,
% which rebuilds MATLAB's ziggurat transform.

A = 477.0991;  B = 2.44158;
offset = 740;  nwin = 102;
not_claimed = [8 11 14 18 30 34 46 53 59 63 69 83];     % markers that are not claimed (see replay.py)

if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(offset + nwin, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(offset + nwin, 1);
end
z = z(offset + 1:offset + nwin);
d = dlmread('Communications-Biology-2024-PMC11227549-10.1038--s42003-024-06489-8-fig5j-cluster-scatter.csv', ',', 1, 0);
pub = d(1:nwin, 3);                       % columns: marker, x_pdf_pt, y_pdf_pt
gen = A + B * z;
same = round(gen * 1000) == round(pub * 1000);
marker = (0:nwin - 1)';
claimed = ~ismember(marker, not_claimed);
fprintf('markers not reproduced at 0.001 pt: %s\n', mat2str(marker(~same)'));
fprintf('%d of %d claimed cells reproduced exactly at their printed precision (0.001 pt)\n', ...
        sum(same & claimed), sum(claimed));
if ~(all(same(claimed)) && all(~same(~claimed)))
  error('replay.m: the claimed cells do not all reproduce');
end
