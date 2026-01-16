# -*- coding: utf-8 -*-
"""
POI Category Classification Model

Multi-label text classification using LSTM to predict POI categories
based on titles and descriptions.

@author: fedib
"""
import json
import re
from pathlib import Path

import pandas as pd
import tensorflow as tf
from keras.layers import Dense, Embedding, LSTM
from keras.models import Sequential
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MultiLabelBinarizer

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent

# Open the JSON file for reading

# =============================================================================
# importing data
# =============================================================================
data_path = PROJECT_ROOT / 'dataset' / 'atlasobscura_data.json'
with open(data_path, 'r', encoding='utf-8') as json_file:
    data = json.load(json_file)
    
columns = ['poi_title', 'poi_description', 'poi_rating', 'poi_categories']
df = pd.DataFrame(columns=columns)

for idx, content in data.items() :
    poi_title= content['title']['en']
    poi_description= content['text']['en']
    poi_rating=content['view_count']['en']
    poi_categories=content['category']

    data_dict = {'poi_title': [poi_title], 'poi_description': [poi_description],
              'poi_rating': [poi_rating], 'poi_categories': [poi_categories]}
    new_row_df = pd.DataFrame(data_dict)
    df = pd.concat([df, new_row_df], ignore_index=True)
    
csv_path = PROJECT_ROOT / 'dataset' / 'atlasobscura.csv'
df.to_csv(csv_path, index=False)

dataframe = pd.read_csv(csv_path)
print(dataframe.head())
# =============================================================================
# data cleaning
# =============================================================================
# Handling missing values
dataframe['poi_categories'].fillna('', inplace=True)  # Replace NaN with empty string
# Cleaning and formatting categories
dataframe['poi_categories'] = dataframe['poi_categories'].apply(lambda x: ';'.join([c.strip() for c in x.split(';')]))
dataframe['poi_categories'] = dataframe['poi_categories'].apply(lambda text: re.sub(r"\s+", " ", re.sub(r"[^A-Za-z]", " ", text)).lower())
dataframe['poi_categories'] = dataframe['poi_categories'].apply(lambda text: ' '.join(x for x in text.split() if len(x) > 2) )

# Cleaning and formatting Description
X = dataframe['poi_title'] + ' ' + dataframe['poi_description'] # Features
X = X.apply(lambda text: re.sub(r"\s+", " ", re.sub(r"[^A-Za-z]", " ", text)).lower())
X = X.apply(lambda text: ' '.join(x for x in text.split() if len(x) > 2) )


mlb = MultiLabelBinarizer() # Split and encode categories
y = mlb.fit_transform(dataframe['poi_categories'])



# =============================================================================
# Data Splitting
# =============================================================================
X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.3, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)

# =============================================================================
# Text Preprocessing
# =============================================================================


tfidf_vectorizer = TfidfVectorizer(max_features=500)  # Adjust max_features as needed
X_train_tfidf = tfidf_vectorizer.fit_transform(X_train)
X_val_tfidf = tfidf_vectorizer.transform(X_val)
X_test_tfidf = tfidf_vectorizer.transform(X_test)

X_train_tfidf.shape
type(X_train_tfidf)
X_val_tfidf.shape
type(X_val_tfidf)
X_test_tfidf.shape
type(X_test_tfidf)



# Create reordered sparse tensors
X_train_tfidf_reordered = tf.sparse.reorder(X_train_tfidf)
X_val_tfidf_reordered = tf.sparse.reorder(X_val_tfidf)
X_test_tfidf_reordered = tf.sparse.reorder(X_test_tfidf)


# Define the number of categories based on the size of your labels
num_categories = y_train.shape[1]

# Build the RNN model
model = Sequential()
model.add(Embedding(input_dim=500, output_dim=100, input_length=X_train_tfidf.shape[1]))
model.add(LSTM(128))
model.add(Dense(num_categories, activation='softmax'))

# Compile the model
model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])

# Print model summary
model.summary()

# Train the model
# history = model.fit(X_train_tfidf_reordered, y_train, validation_data=(X_val_tfidf_reordered, y_val), epochs=10, batch_size=32)
history = model.fit(X_train_tfidf, y_train, validation_data=(X_val_tfidf, y_val), epochs=10, batch_size=32)

# Evaluate the model
loss, accuracy = model.evaluate(X_test_tfidf, y_test)
print(f"Test Loss: {loss:.4f}")
print(f"Test Accuracy: {accuracy:.4f}")







