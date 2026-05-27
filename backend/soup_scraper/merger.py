import pandas as pd


def merge_csv_files(*input_files: str, output_file: str) -> None:
    try:
        df_list = []
        for file in input_files:
            df = pd.read_csv(file)
            df_list.append(df)

        if not df_list:
            print("No input files provided.")
            return

        merged_df = pd.concat(df_list, ignore_index=True)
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
        "warsaw_barbers.csv",
        "warsaw_salons.csv",
        output_file="warsaw_merged.csv",
    )
