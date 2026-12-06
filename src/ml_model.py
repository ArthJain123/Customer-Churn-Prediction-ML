class ML_Model:


  # ---- Saves model result ------
  model_result = pd.DataFrame([])


  def __init__(self,model):
    self.model = model
    
    self.pipe = Pipeline([("scaler",StandardScaler()),
                          ("model",self.model)])
    


# ----------- ModelPerformance ---------
  def performance(self,X_train,y_train):

    cv = StratifiedKFold(n_splits = 10,random_state = 42,shuffle = True)
   
    self.model_score = np.mean(cross_val_score(self.pipe,X_train,y_train,cv = cv,n_jobs = -1,scoring = "f1"))
    return self.model_score



# ------------ Model Training ------------

  def train_model(self,X_train,y_train):

    self.pipe.fit(X_train,y_train)
    return "Model is Trained"



# ----------- Prediction -----------
  def pred(self,X_test):

    self.pred_data  = self.pipe.predict(X_test)
    return self.pred_data.shape
  

  def pred_proba(self,X_test):

    self.proba_data = self.pipe.predict_proba(X_test)[:,1]
    return self.proba_data.shape



# ----------- Model Evalation --------------
  def model_eva(self,X_test,y_test):

    self.pred(X_test)
    self.pred_proba(X_test)


    self.acc = accuracy_score(y_test,self.pred_data)
    self.cm = confusion_matrix(y_test,self.pred_data)
    self.model_pre = precision_score(y_test,self.pred_data)
    self.model_recall = recall_score(y_test,self.pred_data)
    self.f1 = f1_score(y_test,self.pred_data)
    

    # ----------- Roc-Curve --------------

    self.fpr,self.tpr,threshold_roc = roc_curve(y_test,self.proba_data)

    self.auc = roc_auc_score(y_test,self.proba_data)


    # ----------- Precision-Recall-Curve --------------

    self.precision,self.recall,threshold_pr = precision_recall_curve(y_test,self.proba_data)

    self.pr_auc = average_precision_score(y_test,self.proba_data)



    # --------- Result -----------
    self.result = pd.Series(dict(Accuracy = self.acc,
                                 Precision = self.model_pre,
                                 Recall = self.model_recall,
                                 F1 = self.f1,
                                 AUC = self.auc,
                                 PR_AUC = self.pr_auc,
                                 Model_Performance = self.model_score),name = self.pipe[1].__class__.__name__)
 



  def save_result(self,X_test,y_test):
    self.model_eva(X_test,y_test)

    ML_Model.model_result[self.result.name] = self.result

    return ML_Model.model_result



# --------------- Visualization part -------------------

  def visual(self,X_test,y_test):
    self.model_eva(X_test,y_test)

    display = ConfusionMatrixDisplay(confusion_matrix = self.cm,display_labels = ["Stay (0)","Leave [1]"])

    fig , axes = plt.subplots(1,3,figsize = (16,6))


    display.plot(cmap = "Blues",values_format = "d",ax = axes[0])

    axes[0].set_title("Confusion Matrix",fontsize = 20)



    title = [f"ROC Curve (AUC = {self.auc:.2})",
           f"Precision Recall Curve (PR_AUC = {self.pr_auc:.2})"]

    x_axis = ["FPR","Recall"]
    y_axis = ["TPR (Recall)","Precision"]

    x = [self.fpr,self.recall]
    y = [self.tpr,self.precision]


    for val in range(2):

      axes[val + 1].set_title(title[val],fontsize = 20)

      axes[val + 1].set_xlabel(x_axis[val],fontsize = 15)
      axes[val + 1].set_ylabel(y_axis[val],fontsize = 15)

      axes[val + 1].fill_between(x[val],y1 = 0,y2 = y[val],color = "skyblue",alpha = 0.4)

      axes[val + 1].plot(x[val],y[val],color = "blue")

    # ROC_Curve
    axes[1].plot([0,1],[0,1],linestyle = ":")

    # Precision Recall Curve
    axes[2].plot([0,1],[1,0],linestyle = ":")

    plt.tight_layout()
    plt.show()




  
  

  
