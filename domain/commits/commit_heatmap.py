import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# Initialize variables
commit_id = None
data = []

# Read the git history file
with open("log.txt", "r") as file:
    for line in file:
        stripped_line = line.strip()
        if stripped_line:
            if stripped_line.startswith("commit"):
                commit_id = stripped_line.split()[1]  # Getting the commit hash
            else:
                data.append(
                    [commit_id, stripped_line]
                )  # Assuming non-empty lines are file paths

# Create a DataFrame
df = pd.DataFrame(data, columns=["Commit", "File"])

# Drop rows where 'File' might be empty or not a file name
df = df[df["File"].str.contains(".")]

# Create a frequency table
file_counts = df["File"].value_counts().reset_index()
file_counts.columns = ["File", "Updates"]

# Filter the top 20 most updated files for clarity
top_files = file_counts.head(20)
pivot_table = df[df["File"].isin(top_files["File"])].pivot_table(
    index="Commit", columns="File", aggfunc="size", fill_value=0
)

plt.figure(figsize=(16, 12))  # Increased figure size
ax = sns.heatmap(pivot_table, annot=False, cmap="viridis")
plt.title("Heatmap of File Updates in Git Commits", fontsize=16)
plt.xlabel("Files", fontsize=14)
plt.ylabel("Commits", fontsize=14)

# Rotate x and y labels
plt.xticks(rotation=90, fontsize=10)  # Rotate x-axis labels for better fit
plt.yticks(rotation=0, fontsize=10)  # Ensure y-axis labels are readable

# Adjust subplot parameters
plt.subplots_adjust(
    left=0.3, right=0.9, top=0.9, bottom=0.2
)  # Adjusted to add more space

plt.show()
