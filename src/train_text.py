import joblib
import nltk
import pandas as pd
import torch
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from torch import nn

from src.data import read_tickets, to_md
from src.text import (clean_text, embed_texts, preprocess, stemmer,
                      tfidf_manual, tfidf_parts)

LEARNING_RATE = 0.01
EPOCHS = 200

def score_tables(y_true, y_pred, classes):
    p, r, f, n = precision_recall_fscore_support(y_true, y_pred, labels=classes, zero_division=0)
    scores = pd.DataFrame({"category": classes, "precision": p.round(4), "recall": r.round(4),
                           "F1": f.round(4), "test tickets": n})
    matrix = pd.DataFrame(confusion_matrix(y_true, y_pred, labels=classes), columns=classes)
    matrix.insert(0, "true / predicted", classes)
    macro = f1_score(y_true, y_pred, average="macro")
    text = to_md(scores) + f"\nMacro-F1: **{macro:.4f}**\n\nConfusion matrix:\n\n" + to_md(matrix)
    return text, macro, f


if __name__ == "__main__":
    tickets = read_tickets()
    tickets["clean"] = tickets["ticket_text"].apply(clean_text)
    tickets["processed"] = tickets["ticket_text"].apply(preprocess)
    report = "# Ticket text report\n\n"

    
    messy = tickets[tickets["ticket_text"].str.contains("http|@|#")].head(5)
    report += "## 1. Cleaning\n\n" + to_md(messy[["ticket_text", "clean", "processed"]])
    nltk.download("wordnet", quiet=True)
    lemmatizer = WordNetLemmatizer()
    rows = [{"word": w, "stemming (chosen)": stemmer.stem(w), "lemmatization": lemmatizer.lemmatize(w)}
            for w in ["delivery", "delivered", "missing"]]
    report += "\nStemming against lemmatization:\n\n" + to_md(pd.DataFrame(rows))

    
    corpus = tickets["processed"].tolist()
    rows = []
    for name, vectorizer in [("Bag of Words", CountVectorizer()), ("TF-IDF", TfidfVectorizer())]:
        matrix = vectorizer.fit_transform(corpus)
        zeros = 100 * (1 - matrix.nnz / (matrix.shape[0] * matrix.shape[1]))
        rows.append({"matrix": name, "vocabulary size": len(vectorizer.vocabulary_),
                     "shape": matrix.shape, "zero cells (%)": round(zeros, 2)})
    report += "\n## 2. Bag of Words and TF-IDF\n\n" + to_md(pd.DataFrame(rows).astype(object))

    i = tickets.index[tickets["processed"].str.split().apply(lambda words: "refund" in words)][0]
    count, total, docs, having = tfidf_parts(corpus, i, "refund")
    value = tfidf_manual(corpus, i, "refund")
    words = sorted(set(corpus[i].split()), key=lambda w: tfidf_manual(corpus, i, w), reverse=True)
    top = pd.DataFrame({"term": words[:5], "score": [round(tfidf_manual(corpus, i, w), 4) for w in words[:5]]})
    report += (f"\n### TF-IDF by hand\n\nTicket {tickets['ticket_id'][i]}: \"{tickets['ticket_text'][i]}\"\n\n"
               f"After preprocessing: \"{corpus[i]}\"\n\n"
               f"- TF = {count} / {total} = {count / total:.6f}\n"
               f"- IDF = log({docs} / {having}) = log({docs / having:.6f}) = {value / (count / total):.6f}\n"
               f"- TF x IDF = {count / total:.6f} x {value / (count / total):.6f} = {value:.6f}\n"
               f"- tfidf_manual returns {value:.6f}\n\nTop five terms of this ticket:\n\n" + to_md(top))

    
    counts = tickets["category"].value_counts().sort_index()
    report += "\n## 3. Class balance\n\n"
    report += to_md(pd.DataFrame({"category": counts.index, "tickets": counts.values}).astype(object))

    
    train, test = train_test_split(tickets, test_size=0.2, random_state=42, stratify=tickets["category"])
    classes = sorted(tickets["category"].unique())
    tfidf_model = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000, random_state=42))
    tfidf_model.fit(train["processed"], train["category"])
    tfidf_pred = tfidf_model.predict(test["processed"])
    joblib.dump(tfidf_model, "models/ticket_tfidf_v1.pkl")
    text, tfidf_macro, tfidf_f1 = score_tables(test["category"], tfidf_pred, classes)
    report += "\n## 4. Classifier 1: TF-IDF + logistic regression\n\n" + text

    
    X_train = torch.tensor(embed_texts(train["clean"]))
    X_test = torch.tensor(embed_texts(test["clean"]))
    assert X_train.shape[1] == 384 and X_test.shape[1] == 384
    y_train = torch.tensor([classes.index(c) for c in train["category"]])
    y_test = torch.tensor([classes.index(c) for c in test["category"]])

    torch.manual_seed(42)
    network = nn.Sequential(
        nn.Linear(384, 128),
        nn.ReLU(),
        nn.Dropout(0.3),      
        nn.Linear(128, 6))    
    loss_function = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(network.parameters(), lr=LEARNING_RATE)

    losses = []
    for epoch in range(1, EPOCHS + 1):
        network.train()                              
        optimizer.zero_grad()                        
        logits = network(X_train)                    
        loss = loss_function(logits, y_train)        
        loss.backward()                              
        optimizer.step()                             
        if epoch % 10 == 0:
            losses.append({"epoch": epoch, "training loss": round(loss.item(), 4)})
    torch.save(network.state_dict(), "models/ticket_mlp_v1.pt")

    
    network.eval()
    with torch.no_grad():
        train_logits = network(X_train)
        test_logits = network(X_test)
    mlp_pred = [classes[k] for k in test_logits.argmax(dim=1).tolist()]
    text, mlp_macro, mlp_f1 = score_tables(test["category"], mlp_pred, classes)
    check = pd.DataFrame([
        {"part": name, "loss": round(loss_function(logits, y).item(), 4),
         "accuracy": round((logits.argmax(dim=1) == y).float().mean().item(), 4)}
        for name, logits, y in [("train", train_logits, y_train), ("test", test_logits, y_test)]])
    report += ("\n## 5. Classifier 2: MiniLM embeddings + PyTorch network\n\n"
               f"Layers: 384 -> 128 -> ReLU -> Dropout(0.3) -> 6. Adam, learning rate {LEARNING_RATE}, "
               f"{EPOCHS} epochs, CrossEntropyLoss on raw logits.\n\n")
    report += to_md(pd.DataFrame(losses).astype(object)) + "\nTrain against test (evaluation mode):\n\n"
    report += to_md(check) + "\n" + text

    
    compare = pd.DataFrame({"score": ["macro-F1"] + ["F1 " + c for c in classes],
                            "TF-IDF + LR": [round(tfidf_macro, 4)] + list(tfidf_f1.round(4)),
                            "MiniLM + network": [round(mlp_macro, 4)] + list(mlp_f1.round(4))})
    report += "\n## 6. Comparison and errors\n\n" + to_md(compare)

    
    predictions = [("TF-IDF + LR", tfidf_macro, tfidf_pred), ("MiniLM + network", mlp_macro, mlp_pred)]
    predictions.sort(key=lambda item: item[1], reverse=True)
    errors, seen = [], set()
    for name, macro, pred in predictions:
        for (row, ticket), guess in zip(test.iterrows(), pred):
            if guess != ticket["category"] and row not in seen:
                seen.add(row)
                errors.append({"ticket": ticket["ticket_id"], "classifier": name, "text": ticket["ticket_text"],
                               "true": ticket["category"], "predicted": guess,
                               "has second complaint": "yes" if ", also " in ticket["ticket_text"].lower() else "no"})
        report += f"\nMistakes by {name}: {sum(p != t for p, t in zip(pred, test['category']))} of {len(test)}\n"
        if len(seen) >= 5:
            break
    report += "\n" + to_md(pd.DataFrame(errors)) if errors else "\nNo mistakes.\n"

    report += "\n" + open("docs/text_notes.md").read()
    open("docs/text_report.md", "w").write(report)
    print(report)
