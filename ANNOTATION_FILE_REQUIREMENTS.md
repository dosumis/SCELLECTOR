# SCELLECTOR Annotation File Requirements

This document describes the expected format and structure for annotation files used in SCELLECTOR cell type mapping projects.

## 📊 File Location and Format

### **Required Location**
- **Path**: `Projects/<project_name>/Annotations/` directory
- **Example**: `Projects/Astrocytes/Annotations/WMB_Astrocytes.xlsx`

### **Supported File Formats**
- **Excel files (`.xlsx`)** - **Primary expectation**
- **CSV files (`.csv`)** - **Secondary support**

### **File Discovery**
- Code automatically looks for the first `.xlsx` file in the Annotations directory
- Falls back to `.csv` files if no Excel files are found

## 🏗️ Required Column Structure

### **Hierarchical Taxonomy Columns** (Auto-detected)

The system expects hierarchical cell type classification with paired ID/label columns:

| Level | ID Column | Label Column | Description |
|-------|-----------|--------------|-------------|
| Class | `class_id` | `class_label` | Broadest taxonomic level |
| Subclass | `subclass_id` | `subclass_label` | Intermediate level |
| Supertype | `supertype_id` | `supertype_label` | More specific level |
| Cluster | `cluster_id` | `cluster_id_label` | Most specific level |
| Type | `type_id` | `type_label` | Alternative naming |
| Subtype | `subtype_id` | `subtype_label` | Alternative naming |

**Critical**: Must have both ID and label columns for each level to be auto-detected.

### **Marker Gene Columns** (Pattern-based detection)

Any column containing "marker" in the name (case-insensitive) will be parsed for gene markers:

- `cluster.markers.combo`
- `merfish.markers.combo`
- `nt.markers`
- `np.markers`
- `cluster.TF.markers.combo`

**Format**: Comma or semicolon-separated gene names: `"Gfap,Galnt15,Agt"`

### **Anatomical Location Columns** (Specific names expected)

- `anatomical_annotation` - Primary anatomical location description
- `CCF_acronym.freq` - Allen Common Coordinate Framework regions with frequencies
- `CCF_broad.freq` - Broader anatomical regions with frequencies

**Format**: Comma-separated with optional frequency weights: `"CB:0.65,NA:0.34"`

## ✅ Minimum Requirements for Functionality

### **Essential Columns** (at least one required):
1. **Either**:
   - `cluster_id` + `cluster_id_label` (preferred)
   - OR just `cluster_id` (will generate labels as "Cluster_{id}")

2. **At least one marker column** containing "marker" in the name

### **Highly Recommended**:
- At least one anatomical location column (`anatomical_annotation`, `CCF_acronym.freq`, or `CCF_broad.freq`)
- Full hierarchical structure (class → subclass → supertype → cluster)
- Multiple marker columns for comprehensive gene expression data

## 📋 Data Format Expectations

### **Data Types and Formatting**
- **Missing Values**: Code handles NaN/empty cells gracefully
- **Separators**: Supports both comma (`,`) and semicolon (`;`) separation in list fields
- **Encoding**: UTF-8 encoding for text files
- **Row Structure**: Each row represents one distinct cell type/cluster

### **List Field Parsing**
- **Markers**: `"Dao,Efemp1"` or `"Dao;Efemp1"`
- **Regions**: `"CB:0.65,NA:0.34"` (with optional frequencies)
- **Whitespace**: Automatically trimmed from list items

## 📖 Example File Structure

### **Minimal Working Example**
```csv
cluster_id,cluster_id_label,cluster.markers.combo,anatomical_annotation
5207,"5207 Astro-CB NN_1","Dao,Efemp1","CB"
5208,"5208 Astro-NT NN_1","Gfap,Galnt15,Agt","HB CB pia"
```

### **Full Hierarchical Example** (based on WMB format)
```csv
cluster_id,cluster_id_label,supertype_id,supertype_label,subclass_id,subclass_label,class_id,class_label,anatomical_annotation,cluster.markers.combo,CCF_broad.freq
5207,"5207 Astro-CB NN_1",1158,"Astro-CB NN_1",317,"Astro-CB NN",30,"Astro-Epen","CB","Dao,Efemp1","CB:0.65,NA:0.34"
5208,"5208 Astro-NT NN_1",1159,"Astro-NT NN_1",318,"Astro-NT NN",30,"Astro-Epen","HB CB pia","Gfap,Galnt15,Agt","NA:0.57,CB:0.32"
```

## 🔧 System Behavior

### **Automatic Detection**
- **File Discovery**: Finds first `.xlsx` file in Annotations directory
- **Column Detection**: Scans for expected patterns, gracefully handles missing columns
- **Hierarchical Analysis**: Auto-detects taxonomic levels and builds parent-child relationships
- **Marker Extraction**: Parses gene lists from any column containing "marker"
- **Region Parsing**: Extracts anatomical locations from known column names

### **Error Handling**
- Graceful degradation when optional columns are missing
- Automatic fallback naming when labels are absent
- Logging of missing data and parsing issues

### **Performance Considerations**
- Efficient pandas-based loading for large datasets
- Lazy evaluation of hierarchical relationships
- Memory-efficient processing of marker gene lists

## 🚀 Best Practices

### **File Preparation**
1. **Use Excel format** (`.xlsx`) for best compatibility
2. **Include full hierarchy** for optimal mapping granularity
3. **Provide comprehensive marker data** across multiple experimental platforms
4. **Include anatomical annotations** for spatial validation
5. **Use consistent naming** for related projects

### **Quality Checks**
- Verify all cluster IDs are unique
- Ensure marker gene names follow standard nomenclature
- Validate anatomical region names against standard atlases
- Check for missing critical data (IDs, labels, markers)

### **Project Organization**
- Place annotation files in dedicated `Annotations/` subdirectory
- Use descriptive filenames indicating data source and version
- Maintain README.md in Annotations/ directory documenting data provenance

## 🐛 Common Issues and Solutions

### **File Format Errors**
- **Issue**: "UTF-8 codec can't decode" errors
- **Cause**: Excel files being read as text
- **Solution**: Ensure `.xlsx` files are properly detected and read with `pd.read_excel()`

### **Missing Columns**
- **Issue**: "No recognizable cluster columns" warnings
- **Solution**: Ensure either `cluster_id` or `cluster_id_label` columns exist

### **Empty Marker Data**
- **Issue**: No markers detected despite having marker columns
- **Solution**: Check for proper comma/semicolon separation and remove extra whitespace

### **Hierarchical Detection Failures**
- **Issue**: Only cluster-level mapping available
- **Solution**: Add paired ID/label columns for higher taxonomic levels

The annotation file is the foundation of SCELLECTOR's mapping pipeline - investing time in proper formatting and comprehensive data inclusion will significantly improve mapping quality and accuracy.