% Plot original simulator CSV data; no simulation is performed.
clear; clc; close all;
root = fileparts(fileparts(mfilename('fullpath')));
T = readtable(fullfile(root,'results','cache_results.csv'),'TextType','string');
S = readtable(fullfile(root,'results','policy_summary.csv'),'TextType','string');
out = fullfile(root,'graphs'); if ~exist(out,'dir'), mkdir(out); end
names = ["Repeated loop","Sequential scan","Mixed","Mixed"];
policies = ["FIFO","LRU","OPT"];
styles = {'b-o','r--s','g-.^'};
for k=1:4
    figure(k); hold on;
    for j=1:3
        R = sortrows(T(T.workload==names(k) & T.policy==policies(j),:),'capacity_blocks');
        if k==4, y=R.amat_cycles; else, y=R.hit_rate_pct; end
        plot(R.capacity_blocks,y,styles{j},'LineWidth',2,'MarkerSize',8);
    end
    grid on; xlabel('Cache capacity (blocks)'); xticks([2 4 8 16]);
    if k==4, ylabel('AMAT (cycles)'); title('Mixed workload - AMAT'); ylim([0 105]);
    else, ylabel('Hit rate (%)'); title(names(k)); ylim([-3 105]); end
    legend(policies,'Location','best'); hold off;
    exportgraphics(gcf,fullfile(out,sprintf('Figure_%d.png',k)),'Resolution',300);
end
figure(5); bar(S.mean_hit_rate_pct); grid on; xticks(1:3); xticklabels(S.policy); ylabel('Mean hit rate (%)'); title('Overall policy comparison'); ylim([0 50]);
exportgraphics(gcf,fullfile(out,'Figure_5.png'),'Resolution',300);
