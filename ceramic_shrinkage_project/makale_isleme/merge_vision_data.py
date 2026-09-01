#!/usr/bin/env python3
"""
Merge vision extraction data with experiments to get complete dataset
"""

import json
import pandas as pd

def main():
    print("="*60)
    print("MERGING VISION DATA WITH EXPERIMENTS")
    print("="*60)

    # Load the data
    with open('output_correlation/intermediate_230.json', 'r') as f:
        all_results = json.load(f)

    print(f"\nLoaded {len(all_results)} papers")

    # Collect all data including vision extractions
    all_data = []
    vision_data_count = 0
    vision_with_values = 0

    for paper_result in all_results:
        file_name = paper_result['file_name']

        # Check vision data
        if 'vision_data' in paper_result and paper_result['vision_data']:
            for v_data in paper_result['vision_data']:
                if 'extracted_data' in v_data and v_data['extracted_data']:
                    vision_data_count += 1
                    ext_data = v_data['extracted_data']

                    # Extract temperatures
                    temps = ext_data.get('temperatures', [])
                    shrinkages = ext_data.get('shrinkage_values', [])
                    densities = ext_data.get('densities', [])
                    grain_sizes = ext_data.get('grain_sizes', [])

                    # Check table data
                    if 'table_data' in v_data and v_data['table_data']:
                        for table in v_data['table_data']:
                            if 'rows' in table:
                                for row in table['rows']:
                                    data_row = {
                                        'paper': file_name,
                                        'source': 'vision_table',
                                        'confidence': v_data.get('confidence', 0)
                                    }

                                    # Parse table row data
                                    for key, value in row.items():
                                        if 'temp' in key.lower():
                                            try:
                                                data_row['temperature'] = float(str(value).replace('°C', '').strip())
                                            except:
                                                pass
                                        elif 'shrink' in key.lower():
                                            try:
                                                data_row['shrinkage'] = float(str(value).replace('%', '').strip())
                                            except:
                                                pass
                                        elif 'densit' in key.lower():
                                            try:
                                                data_row['density'] = float(str(value).replace('%', '').strip())
                                            except:
                                                pass

                                    if any(k in data_row for k in ['temperature', 'shrinkage', 'density']):
                                        all_data.append(data_row)
                                        vision_with_values += 1

                    # Check graph data
                    if 'graph_data' in v_data and v_data['graph_data']:
                        graph_data = v_data['graph_data']

                        # Handle both list and dict formats
                        graphs_to_process = []
                        if isinstance(graph_data, list):
                            graphs_to_process = graph_data
                        elif isinstance(graph_data, dict):
                            graphs_to_process = [graph_data]

                        for graph in graphs_to_process:
                            if isinstance(graph, dict) and 'data_points' in graph and graph['data_points']:
                                for point in graph['data_points']:
                                    data_row = {
                                        'paper': file_name,
                                        'source': 'vision_graph',
                                        'confidence': v_data.get('confidence', 0)
                                    }

                                    if 'x' in point and 'y' in point:
                                        # Guess what x and y represent based on axis labels
                                        x_label = graph.get('x_axis', '').lower()
                                        y_label = graph.get('y_axis', '').lower()

                                        if 'temp' in x_label:
                                            data_row['temperature'] = point['x']
                                        elif 'temp' in y_label:
                                            data_row['temperature'] = point['y']

                                        if 'shrink' in x_label:
                                            data_row['shrinkage'] = point['x']
                                        elif 'shrink' in y_label:
                                            data_row['shrinkage'] = point['y']

                                        if 'densit' in x_label:
                                            data_row['density'] = point['x']
                                        elif 'densit' in y_label:
                                            data_row['density'] = point['y']

                                    if any(k in data_row for k in ['temperature', 'shrinkage', 'density']):
                                        all_data.append(data_row)
                                        vision_with_values += 1

                    # Use direct extracted values if available
                    if temps and (shrinkages or densities):
                        # Try to pair up values
                        max_len = max(len(temps), len(shrinkages) if shrinkages else 0,
                                     len(densities) if densities else 0)

                        for i in range(max_len):
                            data_row = {
                                'paper': file_name,
                                'source': 'vision_extracted',
                                'confidence': v_data.get('confidence', 0)
                            }

                            if i < len(temps):
                                try:
                                    data_row['temperature'] = float(temps[i])
                                except:
                                    pass

                            if shrinkages and i < len(shrinkages):
                                try:
                                    data_row['shrinkage'] = float(shrinkages[i])
                                except:
                                    pass

                            if densities and i < len(densities):
                                try:
                                    data_row['density'] = float(densities[i])
                                except:
                                    pass

                            if any(k in data_row for k in ['temperature', 'shrinkage', 'density']):
                                all_data.append(data_row)
                                vision_with_values += 1

    print(f"\nVision data processed: {vision_data_count} extractions")
    print(f"Data points with values: {vision_with_values}")
    print(f"Total data points collected: {len(all_data)}")

    if all_data:
        # Create DataFrame
        df = pd.DataFrame(all_data)

        # Convert to numeric types
        for col in ['temperature', 'shrinkage', 'density']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # Show statistics
        print("\n📊 Data Coverage from Vision:")
        for col in ['temperature', 'shrinkage', 'density']:
            if col in df.columns:
                count = df[col].notna().sum()
                print(f"  {col}: {count} values")
                if count > 0:
                    col_min = df[col].min()
                    col_max = df[col].max()
                    if pd.notna(col_min) and pd.notna(col_max):
                        print(f"    Range: {col_min:.1f} - {col_max:.1f}")

        # Save to CSV
        csv_path = 'output_correlation/vision_extracted_data.csv'
        df.to_csv(csv_path, index=False)
        print(f"\n💾 Saved CSV: {csv_path}")

        # Correlation analysis
        if 'temperature' in df.columns and 'shrinkage' in df.columns:
            temp_shrink = df[['temperature', 'shrinkage']].dropna()
            if len(temp_shrink) >= 2:
                correlation = temp_shrink.corr().iloc[0, 1]
                print(f"\n🔍 Temperature vs Shrinkage Correlation:")
                print(f"  Data points: {len(temp_shrink)}")
                print(f"  Correlation coefficient: {correlation:.3f}")

        # Save to Excel
        excel_path = 'output_correlation/vision_analysis.xlsx'
        with pd.ExcelWriter(excel_path) as writer:
            df.to_excel(writer, sheet_name='All Data', index=False)

            # Summary by paper
            paper_summary = df.groupby('paper').size().reset_index(name='data_points')
            paper_summary.to_excel(writer, sheet_name='Papers', index=False)

        print(f"💾 Saved Excel: {excel_path}")

    else:
        print("\n❌ No numerical data found in vision extractions")

    print("\n" + "="*60)
    print("✅ Check output_correlation/ folder for vision data")
    print("="*60)

if __name__ == "__main__":
    main()