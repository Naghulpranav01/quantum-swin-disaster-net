"""
Performance Metrics Viewer - Display all training results in a nice format
Run this after training to see all model performance metrics
"""
import json
import os
from pathlib import Path
from tabulate import tabulate
import sys

def load_metrics(results_dir='experiments/results'):
    """Load all metrics JSON files from results directory"""
    results_path = Path(results_dir)
    metrics_data = {}
    
    if not results_path.exists():
        print(f"❌ Results directory not found: {results_dir}")
        return None
    
    # Find all *_metrics.json files
    for metrics_file in results_path.glob('*_metrics.json'):
        model_name = metrics_file.stem.replace('_metrics', '')
        try:
            with open(metrics_file, 'r') as f:
                metrics_data[model_name] = json.load(f)
        except Exception as e:
            print(f"⚠️  Error reading {metrics_file}: {e}")
    
    return metrics_data if metrics_data else None


def display_metrics_summary(metrics_data):
    """Display a summary table of all model performances"""
    if not metrics_data:
        return
    
    print("\n" + "="*80)
    print("DISASTER CLASSIFIER - PERFORMANCE METRICS SUMMARY")
    print("="*80)
    
    # Prepare summary data
    summary_data = []
    for model_name, metrics in metrics_data.items():
        summary_data.append([
            model_name.upper(),
            f"{metrics['accuracy']:.4f}",
            f"{metrics['macro_precision']:.4f}",
            f"{metrics['macro_recall']:.4f}",
            f"{metrics['macro_f1']:.4f}"
        ])
    
    # Sort by accuracy (descending)
    summary_data.sort(key=lambda x: float(x[1]), reverse=True)
    
    headers = ["Model", "Accuracy", "Precision", "Recall", "F1-Score"]
    print("\n📊 Model Performance Comparison:\n")
    print(tabulate(summary_data, headers=headers, tablefmt="grid", floatfmt=".4f"))
    
    # Highlight best model
    best_model = summary_data[0]
    print(f"\n🏆 BEST MODEL: {best_model[0]} (Accuracy: {best_model[1]})")


def display_confusion_matrices(metrics_data):
    """Display confusion matrices for all models"""
    if not metrics_data:
        return
    
    print("\n" + "="*80)
    print("CONFUSION MATRICES")
    print("="*80)
    
    class_names = ['Flood', 'Fire', 'Earthquake', 'Cyclone', 'Landslide', 'Normal', 'DisasterDataset']
    
    for model_name, metrics in metrics_data.items():
        confusion = metrics.get('confusion')
        if confusion is None:
            continue
        
        print(f"\n{model_name.upper()} Confusion Matrix:")
        print("-" * 80)
        
        # Create table with class names
        confusion_table = []
        for i, row in enumerate(confusion):
            confusion_table.append([class_names[i]] + row)
        
        headers = ['True\\Pred'] + [f"P{i}" for i in range(len(class_names))]
        print(tabulate(confusion_table, headers=headers, tablefmt="grid"))
        
        # Calculate per-class accuracy
        print(f"\nPer-class metrics ({model_name.upper()}):")
        per_class = []
        for i, class_name in enumerate(class_names):
            tp = confusion[i][i]
            total = sum(confusion[i])
            accuracy = tp / total if total > 0 else 0
            per_class.append([class_name, total, tp, f"{accuracy:.4f}"])
        
        print(tabulate(per_class, headers=["Class", "Samples", "Correct", "Recall"], tablefmt="simple"))


def display_detailed_metrics(metrics_data):
    """Display detailed metrics for each model"""
    if not metrics_data:
        return
    
    print("\n" + "="*80)
    print("DETAILED PERFORMANCE METRICS")
    print("="*80)
    
    for model_name, metrics in metrics_data.items():
        print(f"\n📈 {model_name.upper()} Model Metrics:")
        print("-" * 80)
        
        detail_data = [
            ["Accuracy", f"{metrics['accuracy']:.6f}"],
            ["Macro Precision", f"{metrics['macro_precision']:.6f}"],
            ["Macro Recall", f"{metrics['macro_recall']:.6f}"],
            ["Macro F1-Score", f"{metrics['macro_f1']:.6f}"],
        ]
        
        print(tabulate(detail_data, headers=["Metric", "Value"], tablefmt="simple"))


def create_metrics_report(metrics_data, output_file='experiments/results/METRICS_REPORT.txt'):
    """Create a text report of all metrics"""
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        f.write("="*80 + "\n")
        f.write("DISASTER CLASSIFIER - PERFORMANCE METRICS REPORT\n")
        f.write("="*80 + "\n\n")
        
        # Summary table
        f.write("SUMMARY:\n")
        f.write("-"*80 + "\n")
        summary_data = []
        for model_name, metrics in metrics_data.items():
            summary_data.append([
                model_name.upper(),
                f"{metrics['accuracy']:.4f}",
                f"{metrics['macro_precision']:.4f}",
                f"{metrics['macro_recall']:.4f}",
                f"{metrics['macro_f1']:.4f}"
            ])
        
        summary_data.sort(key=lambda x: float(x[1]), reverse=True)
        headers = ["Model", "Accuracy", "Precision", "Recall", "F1-Score"]
        f.write(tabulate(summary_data, headers=headers, tablefmt="grid") + "\n\n")
        
        # Best model
        best = summary_data[0]
        f.write(f"BEST MODEL: {best[0]} with Accuracy: {best[1]}\n\n")
        
        # Detailed metrics
        f.write("DETAILED METRICS:\n")
        f.write("="*80 + "\n")
        for model_name, metrics in metrics_data.items():
            f.write(f"\n{model_name.upper()}:\n")
            f.write(f"  Accuracy:  {metrics['accuracy']:.6f}\n")
            f.write(f"  Precision: {metrics['macro_precision']:.6f}\n")
            f.write(f"  Recall:    {metrics['macro_recall']:.6f}\n")
            f.write(f"  F1-Score:  {metrics['macro_f1']:.6f}\n")
    
    print(f"\n✓ Report saved to {output_path}")
    return output_path


def main():
    """Main function to display all metrics"""
    print("\n🔍 Loading metrics from experiments/results/...")
    
    metrics_data = load_metrics()
    
    if not metrics_data:
        print("\n❌ No metrics found. Please run training first:")
        print("   python train.py --model cnn --epochs 20")
        print("   python train.py --model quantum --epochs 20")
        print("   python train.py --model svm")
        print("   python train.py --model hybrid --epochs 20")
        sys.exit(1)
    
    print(f"✓ Loaded metrics for {len(metrics_data)} model(s): {', '.join(metrics_data.keys())}\n")
    
    # Display all information
    display_metrics_summary(metrics_data)
    display_detailed_metrics(metrics_data)
    display_confusion_matrices(metrics_data)
    
    # Create report file
    create_metrics_report(metrics_data)
    
    print("\n" + "="*80)
    print("✅ Metrics display complete!")
    print("="*80 + "\n")


if __name__ == '__main__':
    main()
