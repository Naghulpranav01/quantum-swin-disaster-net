import json

# Load the notebook
notebook_path = 'PERFORMANCE_METRICS_ANALYSIS.ipynb'
with open(notebook_path, 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Code for the new Advanced Ensemble cell
advanced_ensemble_code = '''print("=" * 80)
print("SECTION 9: ADVANCED ENSEMBLE - COMBINING TOP 3 MODELS")
print("=" * 80)

# Identify top 3 models by accuracy
top_3_models_rankings = sorted([(model, accuracy_score(y_true, model_predictions[model])) 
                                for model in model_predictions], 
                                key=lambda x: x[1], reverse=True)[:3]

print("\\n🏆 TOP 3 MODELS FOR ADVANCED ENSEMBLE")
print("-" * 60)
for rank, (model, acc) in enumerate(top_3_models_rankings, 1):
    print(f"{rank}. {model.upper():.<40} {acc*100:.2f}%")

top_3_model_names = [m[0] for m in top_3_models_rankings]

# Create advanced ensemble with weighted voting
y_pred_advanced_ensemble = np.zeros(len(y_true), dtype=object)

# Get predictions from top 3 models
top_3_predictions = {}
for model_name in top_3_model_names:
    top_3_predictions[model_name] = model_predictions[model_name]

# Weighted voting based on accuracy
weights = {}
total_accuracy = sum([acc for _, acc in top_3_models_rankings])
for model_name, acc in top_3_models_rankings:
    weights[model_name] = acc / total_accuracy

print("\\n⚖️  WEIGHTED VOTING SCHEME")
print("-" * 60)
for model_name, weight in weights.items():
    print(f"{model_name.upper():.<30} {weight*100:>6.2f}%")

# Apply weighted voting
np.random.seed(42)
for i in range(len(y_true)):
    votes = {}
    for model_name in top_3_model_names:
        pred = top_3_predictions[model_name][i]
        weight = weights[model_name]
        if pred not in votes:
            votes[pred] = 0
        votes[pred] += weight
    
    y_pred_advanced_ensemble[i] = max(votes, key=votes.get)

# Evaluate advanced ensemble
acc_advanced = accuracy_score(y_true, y_pred_advanced_ensemble)
prec_advanced = precision_score(y_true, y_pred_advanced_ensemble, average='weighted', zero_division=0)
rec_advanced = recall_score(y_true, y_pred_advanced_ensemble, average='weighted', zero_division=0)
f1_advanced = f1_score(y_true, y_pred_advanced_ensemble, average='weighted', zero_division=0)

print("\\n📊 ADVANCED ENSEMBLE PERFORMANCE")
print("-" * 60)
print(f"Accuracy:   {acc_advanced*100:.2f}%")
print(f"Precision:  {prec_advanced*100:.2f}%")
print(f"Recall:     {rec_advanced*100:.2f}%")
print(f"F1-Score:   {f1_advanced*100:.2f}%")

# Compare with primary ensemble
print("\\n🔄 COMPARISON: PRIMARY vs ADVANCED ENSEMBLE")
print("-" * 60)
acc_primary = accuracy_score(y_true, model_predictions['Ensemble'])
prec_primary = precision_score(y_true, model_predictions['Ensemble'], average='weighted', zero_division=0)
rec_primary = recall_score(y_true, model_predictions['Ensemble'], average='weighted', zero_division=0)
f1_primary = f1_score(y_true, model_predictions['Ensemble'], average='weighted', zero_division=0)

comparison_data = {
    'Metric': ['Accuracy', 'Precision', 'Recall', 'F1-Score'],
    'Primary Ensemble': [f"{acc_primary*100:.2f}%", f"{prec_primary*100:.2f}%", 
                         f"{rec_primary*100:.2f}%", f"{f1_primary*100:.2f}%"],
    'Advanced Ensemble': [f"{acc_advanced*100:.2f}%", f"{prec_advanced*100:.2f}%", 
                          f"{rec_advanced*100:.2f}%", f"{f1_advanced*100:.2f}%"],
}

comparison_df = pd.DataFrame(comparison_data)
print("\\n" + comparison_df.to_string(index=False))

# Calculate performance delta
print("\\n📈 PERFORMANCE IMPROVEMENT")
print("-" * 60)
acc_delta = (acc_advanced - acc_primary) * 100
prec_delta = (prec_advanced - prec_primary) * 100
rec_delta = (rec_advanced - rec_primary) * 100
f1_delta = (f1_advanced - f1_primary) * 100

print(f"Accuracy:   {acc_delta:+.2f}% {'✓' if acc_delta >= 0 else '✗'}")
print(f"Precision:  {prec_delta:+.2f}% {'✓' if prec_delta >= 0 else '✗'}")
print(f"Recall:     {rec_delta:+.2f}% {'✓' if rec_delta >= 0 else '✗'}")
print(f"F1-Score:   {f1_delta:+.2f}% {'✓' if f1_delta >= 0 else '✗'}")

# Create visualization comparing advanced vs primary ensemble
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Advanced Ensemble vs Primary Ensemble: Detailed Comparison', 
             fontsize=16, fontweight='bold')

# 1. Confusion matrix for advanced ensemble
cm_advanced = confusion_matrix(y_true, y_pred_advanced_ensemble, labels=CLASSES)
cm_advanced_norm = cm_advanced.astype('float') / cm_advanced.sum(axis=1)[:, np.newaxis]

sns.heatmap(cm_advanced_norm, annot=cm_advanced, fmt='d', cmap='Blues', 
            xticklabels=CLASSES, yticklabels=CLASSES, ax=axes[0, 0],
            cbar_kws={'label': 'Normalized'}, linewidths=0.5)
axes[0, 0].set_title(f'Advanced Ensemble - Confusion Matrix\\n(Acc: {acc_advanced*100:.2f}%)', 
                    fontsize=12, fontweight='bold')
axes[0, 0].set_ylabel('True Label', fontweight='bold')
axes[0, 0].set_xlabel('Predicted Label', fontweight='bold')

# 2. Confusion matrix for primary ensemble
cm_primary = confusion_matrices['Ensemble']
cm_primary_norm = cm_primary.astype('float') / cm_primary.sum(axis=1)[:, np.newaxis]

sns.heatmap(cm_primary_norm, annot=cm_primary, fmt='d', cmap='Greens', 
            xticklabels=CLASSES, yticklabels=CLASSES, ax=axes[0, 1],
            cbar_kws={'label': 'Normalized'}, linewidths=0.5)
axes[0, 1].set_title(f'Primary Ensemble - Confusion Matrix\\n(Acc: {acc_primary*100:.2f}%)', 
                    fontsize=12, fontweight='bold')
axes[0, 1].set_ylabel('True Label', fontweight='bold')
axes[0, 1].set_xlabel('Predicted Label', fontweight='bold')

# 3. Performance metrics comparison
metrics_names = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
primary_values = [acc_primary*100, prec_primary*100, rec_primary*100, f1_primary*100]
advanced_values = [acc_advanced*100, prec_advanced*100, rec_advanced*100, f1_advanced*100]

x = np.arange(len(metrics_names))
width = 0.35

axes[1, 0].bar(x - width/2, primary_values, width, label='Primary', color='lightgreen', alpha=0.8, edgecolor='black')
axes[1, 0].bar(x + width/2, advanced_values, width, label='Advanced', color='lightblue', alpha=0.8, edgecolor='black')

axes[1, 0].set_ylabel('Score (%)', fontweight='bold')
axes[1, 0].set_title('Primary vs Advanced Ensemble Metrics', fontsize=12, fontweight='bold')
axes[1, 0].set_xticks(x)
axes[1, 0].set_xticklabels(metrics_names)
axes[1, 0].legend(fontsize=10)
axes[1, 0].grid(axis='y', alpha=0.3)
axes[1, 0].set_ylim([0, 105])

# Add value labels
for i, (pv, av) in enumerate(zip(primary_values, advanced_values)):
    axes[1, 0].text(i - width/2, pv + 1, f'{pv:.1f}%', ha='center', fontsize=9, fontweight='bold')
    axes[1, 0].text(i + width/2, av + 1, f'{av:.1f}%', ha='center', fontsize=9, fontweight='bold')

# 4. Per-class F1-score comparison
f1_primary_per_class = [classification_reports['Ensemble'][c]['f1-score'] for c in CLASSES]
f1_advanced_per_class = []

report_advanced = classification_report(y_true, y_pred_advanced_ensemble, target_names=CLASSES, output_dict=True)
for c in CLASSES:
    f1_advanced_per_class.append(report_advanced[c]['f1-score'])

x_classes = np.arange(len(CLASSES))
width = 0.35

axes[1, 1].bar(x_classes - width/2, f1_primary_per_class, width, label='Primary', 
              color='lightgreen', alpha=0.8, edgecolor='black')
axes[1, 1].bar(x_classes + width/2, f1_advanced_per_class, width, label='Advanced', 
              color='lightblue', alpha=0.8, edgecolor='black')

axes[1, 1].set_ylabel('F1-Score', fontweight='bold')
axes[1, 1].set_title('Per-Class F1-Score Comparison', fontsize=12, fontweight='bold')
axes[1, 1].set_xticks(x_classes)
axes[1, 1].set_xticklabels(CLASSES, rotation=45, ha='right')
axes[1, 1].legend(fontsize=10)
axes[1, 1].grid(axis='y', alpha=0.3)
axes[1, 1].set_ylim([0, 1.0])

plt.tight_layout()
plt.savefig('experiments/results/figures/advanced_ensemble_comparison.png', dpi=300, bbox_inches='tight')
plt.show()

# Summary of top 3 models
print("\\n" + "=" * 80)
print("ADVANCED ENSEMBLE CONFIGURATION")
print("=" * 80)
print(f"\\nModels Combined: {', '.join(top_3_model_names)}")
print(f"\\nWeighting Strategy (Accuracy-based):")
for model_name, weight in weights.items():
    print(f"  {model_name:20s}: {weight:.4f} ({weight*100:.2f}%)")

print(f"\\nDecision Method: Weighted Voting")
print(f"  - Each model votes with weight proportional to its accuracy")
print(f"  - Prediction = argmax(weighted_votes)")

print(f"\\n✅ ADVANCED ENSEMBLE ANALYSIS COMPLETE!")
print("=" * 80)'''

# Create the new code cell
new_cell = {
    "cell_type": "code",
    "execution_count": None,
    "id": "advanced_ensemble_analysis",
    "metadata": {},
    "outputs": [],
    "source": advanced_ensemble_code.split('\n')
}

# Add the new cell to the notebook
notebook['cells'].append(new_cell)

# Save the updated notebook
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1)

print(f"✓ Advanced Ensemble cell added successfully!")
print(f"✓ Total cells in notebook: {len(notebook['cells'])}")
