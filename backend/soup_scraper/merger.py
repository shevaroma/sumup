import pandas as pd


def merge_csv_files(file1: str, file2: str, output_file: str) -> None:
    try:
        df1 = pd.read_csv(file1)
        df2 = pd.read_csv(file2)
        merged_df = pd.concat([df1, df2], ignore_index=True)
        merged_df = merged_df.drop_duplicates(subset=["name", "address"])
        merged_df.to_csv(output_file, index=False, encoding="utf-8-sig")
        print(f"Merged file saved as: {output_file}")
        print(f"Total rows: {len(merged_df)}")
    except FileNotFoundError as e:
        print(f"Error: One of the files was not found: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    merge_csv_files(
        file1="warsaw_barbers.csv",
        file2="warsaw_salons.csv",
        output_file="warsaw_merged.csv",
    )
