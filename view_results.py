"""
Performance Metrics Viewer and Reporter
Displays metrics from training results in a formatted, readable way.
Supports table export and per-class performance analysis.
"""

import json
import csv
from pathlib import Path
import numpy as np
from tabulate import tabulate
import sys

class MetricsReporter:
    def __init__(self, results_dir='experiments/results'):
        self.results_dir = Path(results_dir)
        self.models = ['cnn', 'quantum', 'svm', 'hybrid', 'convex_quantum', 'true_hybrid']
        self.class_names = ['Flood', 'Fire', 'Earthquake', 'Cyclone', 'Landslide', 'Normal', 'DisasterDataset']
    
    def load_metrics(self, model_name):
        """Load metrics JSON file for a model."""
        metrics_file = self.results_dir / f'{model_name}_metrics.json'
        if not metrics_file.exists():
            return None
        
        with open(metrics_file, 'r') as f:
            return json.load(f)
    
    def export_comparison_to_csv(self):
        """Export comparison metrics to CSV file."""
        csv_path = self.results_dir / 'metrics_comparison.csv'
        
        with open(csv_path, 'w', newline='') as csvf:
            writer = csv.writer(csvf)
            
            # Headers
            writer.writerow(['Model', 'Accuracy', 'Precision', 'Recall', 'F1-Score'])
            
            # Data rows
            for model_name in self.models:
                metrics = self.load_metrics(model_name)
                if metrics:
                    writer.writerow([
                        model_name.upper(),
                        f"{metrics['accuracy']:.4f}",
                        f"{metrics['macro_precision']:.4f}",
                        f"{metrics['macro_recall']:.4f}",
                        f"{metrics['macro_f1']:.4f}",
                    ])
        
        print(f"✓ Metrics exported to: {csv_path}")
    
    def print_single_model_report(self, model_name):
        """Print detailed report for a single model."""
        metrics = self.load_metrics(model_name)
        if metrics is None:
            print(f"✗ No metrics found for {model_name}")
            return
        
        print("\n" + "="*90)
        print(f"  {model_name.upper()} MODEL - DETAILED PERFORMANCE REPORT")
        print("="*90)
        
        # Overall metrics
        print("\n📊 OVERALL CLASSIFICATION METRICS:")
        print("-" * 90)
        overall_data = [
            ["Accuracy", f"{metrics['accuracy']:.4f}", f"{metrics['accuracy']*100:.2f}%"],
            ["Macro Precision", f"{metrics['macro_precision']:.4f}", "Unweighted average"],
            ["Macro Recall", f"{metrics['macro_recall']:.4f}", "Unweighted average"],
            ["Macro F1-Score", f"{metrics['macro_f1']:.4f}", "Unweighted average"],
        ]
        print(tabulate(overall_data, headers=["Metric", "Score", "Details"], 
                      tablefmt="fancy_grid", floatfmt=".4f"))
        
        # Per-class metrics if available
        if 'per_class_metrics' in metrics:
            print("\n📈 PER-CLASS METRICS:")
            print("-" * 90)
            class_data = []
            for i, class_name in enumerate(self.class_names):
                if i < len(metrics['per_class_metrics']):
                    cm = metrics['per_class_metrics'][i]
                    class_data.append([
                        class_name,
                        f"{cm.get('precision', 0):.4f}",
                        f"{cm.get('recall', 0):.4f}",
                        f"{cm.get('f1', 0):.4f}",
                        int(cm.get('support', 0))
                    ])
            
            if class_data:
                print(tabulate(class_data, 
                             headers=["Class", "Precision", "Recall", "F1-Score", "Support"],
                             tablefmt="fancy_grid", floatfmt=".4f"))
        
        # Confusion matrix
        print("\n🎯 CONFUSION MATRIX:")
        print("-" * 90)
        confusion = np.array(metrics['confusion'])
        
        # Print it as a table
        header = ['True→Pred'] + [name[:4] for name in self.class_names]
        rows = []
        for i, true_label in enumerate(self.class_names):
            row = [true_label[:4]] + [str(int(x)) for x in confusion[i]]
            rows.append(row)
        print(tabulate(rows, headers=header, tablefmt="fancy_grid"))
        
        print("="*90)
    
    def print_comparison_report(self):
        """Print comparison of all models in table format."""
        print("\n" + "="*120)
        print("  COMPREHENSIVE PERFORMANCE COMPARISON - ALL MODELS")
        print("="*120 + "\n")
        
        comparison_data = []
        for model_name in self.models:
            metrics = self.load_metrics(model_name)
            if metrics:
                comparison_data.append([
                    model_name.upper(),
                    f"{metrics['accuracy']:.4f}",
                    f"{metrics['accuracy']*100:.2f}%",
                    f"{metrics['macro_precision']:.4f}",
                    f"{metrics['macro_recall']:.4f}",
                    f"{metrics['macro_f1']:.4f}",
                ])
        
        if not comparison_data:
            print("⚠️  No metrics found for any models.")
            return
        
        headers = ["Model", "Accuracy", "Acc %", "Precision", "Recall", "F1-Score"]
        print(tabulate(comparison_data, headers=headers, tablefmt="fancy_grid", floatfmt=".4f"))
        
        # Find best model by each metric
        accs = [float(row[1]) for row in comparison_data]
        prec = [float(row[3]) for row in comparison_data]
        rec = [float(row[4]) for row in comparison_data]
        f1s = [float(row[5]) for row in comparison_data]
        
        best_acc_idx = np.argmax(accs)
        best_prec_idx = np.argmax(prec)
        best_rec_idx = np.argmax(rec)
        best_f1_idx = np.argmax(f1s)
        
        print("\n🏆 LEADERBOARD (Best Performers):")
        print("-" * 120)
        leaderboard = [
            ["Best Accuracy", comparison_data[best_acc_idx][0], comparison_data[best_acc_idx][2]],
            ["Best Precision", comparison_data[best_prec_idx][0], comparison_data[best_prec_idx][3]],
            ["Best Recall", comparison_data[best_rec_idx][0], comparison_data[best_rec_idx][4]],
            ["Best F1-Score", comparison_data[best_f1_idx][0], comparison_data[best_f1_idx][5]],
        ]
        print(tabulate(leaderboard, headers=["Metric", "Model", "Score"], 
                      tablefmt="fancy_grid", floatfmt=".4f"))
        
        print("="*120)
    
    
    def print_summary_box(self):
        """Print a summary box of all metrics."""
        print("\n" + "╔" + "="*68 + "╗")
        print("║" + " "*15 + "DISASTER CLASSIFIER - RESULTS SUMMARY" + " "*15 + "║")
        print("╚" + "="*68 + "╝\n")
        
        for model_name in self.models:
            metrics = self.load_metrics(model_name)
            if metrics:
                acc_pct = metrics['accuracy'] * 100
                print(f"  [{model_name.upper():8}] Accuracy: {acc_pct:5.2f}% | "
                      f"Precision: {metrics['macro_precision']:.4f} | "
                      f"F1: {metrics['macro_f1']:.4f}")
        
        print("\n" + "="*70)


def main():
    """Main function - print all reports."""
    reporter = MetricsReporter()
    
    print("╔" + "="*118 + "╗")
    print("║" + " "*30 + "DISASTER CLASSIFIER - PERFORMANCE REPORT" + " "*48 + "║")
    print("╚" + "="*118 + "╝")
    
    # Print summary
    reporter.print_summary_box()
    
    # Print comparison
    reporter.print_comparison_report()
    
    # Print individual reports
    for model in reporter.models:
        reporter.print_single_model_report(model)
    
    # Export to CSV
    try:
        reporter.export_comparison_to_csv()
    except Exception as e:
        print(f"⚠️  Could not export to CSV: {e}")
    
    # Print directory info
    print("\n📁 RESULTS LOCATION:")
    print(f"   Location: {reporter.results_dir.absolute()}")
    metrics_files = list((reporter.results_dir).glob('*_metrics.json'))
    figure_files = list((reporter.results_dir / 'figures').glob('*.png')) if (reporter.results_dir / 'figures').exists() else []
    print(f"   📊 Metrics files: {len(metrics_files)} total")
    for mf in metrics_files:
        print(f"       • {mf.name}")
    print(f"   📈 Figure files: {len(figure_files)} total")
    for ff in figure_files[:5]:
        print(f"       • {ff.name}")
    if len(figure_files) > 5:
        print(f"       ... and {len(figure_files) - 5} more")
    print("\n")


if __name__ == '__main__':
    main()
