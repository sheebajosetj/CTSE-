import pandas as pd
import os
import logging

# === Setup Logging ===
logging.basicConfig(filename='sku_mapper.log', level=logging.INFO, format='%(asctime)s - %(message)s')#Tells Python to write log messages to a file named sku_mapper.log
# level=logging.INFO Sets the logging level to INFO, so only messages with severity INFO and above (like WARNING, ERROR, CRITICAL) will be logged. Messages with level DEBUG will be ignored.


# === Master Mapping Loader ===
class SKUMappingLoader:#defines a new class
    def __init__(self, mapping_file: str, sheet_name: str = "Combos skus"): #constructor (__init__) , parameters: mapping_file: str, sheet_name: str = "Combos skus"
        self.mapping_file = mapping_file # Is set to mapping_file_path 
        self.sheet_name = sheet_name
        self.mapping_df = self.load_mapping()

    def load_mapping(self) -> pd.DataFrame:
        logging.info("Loading SKU to MSKU mapping file")

        df = pd.read_excel(self.mapping_file, sheet_name=self.sheet_name)
        df.columns = df.columns.str.strip()

        melted = df.melt(
            id_vars=["Combo"],
            value_vars=["SKU1", "SKU2", "SKU3"],  # Add more if needed
            value_name="SKU" # Take the values from "SKU1", "SKU2", "SKU3", and put them into a single column called "SKU" (you name it with value_name="SKU").
        ).dropna(subset=["SKU"])

        final_df = melted.rename(columns={"Combo": "MSKU"})

        print("Final mapping columns:", final_df.columns.tolist())  # ✅ Optional logging
        return final_df




# === SKU Mapper ===
class SKUMapper:
    def __init__(self, mapping_df: pd.DataFrame):
        self.mapping_df = mapping_df

    def map_skus(self, sales_df: pd.DataFrame, sku_column: str = "SKU") -> pd.DataFrame:
        logging.info("Mapping SKUs to MSKUs")
        merged_df = sales_df.merge(self.mapping_df, on="SKU", how="left")
        missing = merged_df[merged_df["MSKU"].isnull()]
        if not missing.empty:
            logging.warning(f"Missing mappings for SKUs: {missing['SKU'].unique()}")
        return merged_df

# === Input Processor ===
class InputProcessor:
    def __init__(self, base_folder: str, folders: list):
        self.base_folder = base_folder
        self.folders = folders

    def load_sales_data(self) -> pd.DataFrame:
        logging.info("Loading sales data from multiple folders")
        sales_data = []
        for folder in self.folders:
            folder_path = os.path.join(self.base_folder, folder)
            if not os.path.exists(folder_path):
                logging.error(f"Folder not found: {folder_path}")
                continue
            for file in os.listdir(folder_path):
                if file.endswith(".csv"):
                    try:
                        df = pd.read_csv(os.path.join(folder_path, file))
                        df['Marketplace'] = folder
                        sales_data.append(df)
                    except Exception as e:
                        logging.error(f"Error reading file {file}: {e}")
        if sales_data:
            return pd.concat(sales_data, ignore_index=True)
        else:
            return pd.DataFrame()

# === Example Usage ===
if __name__ == "__main__":
    base_path = "C:/Users/sheeb/CSTE/sales_data"  # Change this to your folder path
    folders = ["CSTE AMAZON", "CSTE FK", "GL FK", "RUDRAV MEESHO"]
    mapping_file_path = "C:/Users/sheeb/CSTE/WMS-04-02.xlsx"  # Change this to your mapping file path

    input_processor = InputProcessor(base_folder=base_path, folders=folders)
    sales_df = input_processor.load_sales_data()

    if not sales_df.empty:
        mapping_loader = SKUMappingLoader(mapping_file=mapping_file_path)
        sku_mapper = SKUMapper(mapping_df=mapping_loader.mapping_df)
        cleaned_sales = sku_mapper.map_skus(sales_df=sales_df)

        output_path = "C:/Users/sheeb/CSTE/cleaned_sales.csv"
        cleaned_sales.to_csv(output_path, index=False)
        print(f"Cleaned sales data saved to: {output_path}")
    else:
        print("No sales data found.")

df = pd.read_excel("yourfile.xlsx", sheet_name="Combos skus")
print(df.head())

    