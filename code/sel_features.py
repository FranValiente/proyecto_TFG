#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import gc
import matplotlib.pyplot as plt
import arfs.feature_selection.allrelevant as arfsgroot
from arfs.benchmark import highlight_tick

data = pd.read_csv('dataset_corregido.csv')
sel_target = [i for i in data.columns if 'dx_' in i]

data_new = data[[i for i in data.columns if not i in sel_target]]
data_new.loc[:,'Normal'] = data['dx_426783006']
data_new = data_new.iloc[:,1:]

def testing_estimators(X, y, sample_weight=None, objective="binary"):
    feat_selector = arfsgroot.GrootCV(
        objective=objective, cutoff=1, n_folds=5, n_iter=25
    )
    feat_selector.fit(X, y, sample_weight)
    print(f'The selected features: {feat_selector.get_feature_names_out()}')
    print(f"The naive ranking: {feat_selector.ranking_absolutes_}")
    fig = feat_selector.plot_importance(n_feat_per_inch=5)

    # highlight synthetic random variable
    fig = highlight_tick(figure=fig, str_match="random")
    plt.tight_layout()
    plt.savefig('sel_5_25_total.pdf',bbox_inches='tight')
    plt.show()
    gc.enable()
    del feat_selector
    gc.collect()


N=1000
X_tmp = data_new.iloc[:,:-1]
y = data_new.iloc[:,-1]

testing_estimators(X=X_tmp, y=y, objective="binary")