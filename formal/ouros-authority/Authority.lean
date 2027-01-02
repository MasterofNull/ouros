inductive Actor where
  | owner | agent
  deriving DecidableEq

inductive Action where
  | routine | irreversible

structure Capability where
  admitted : Bool

def canPublishReceipt (author reviewer commitSha receiptSha : String) : Bool :=
  author != "" && reviewer != "" && commitSha != "" && receiptSha != "" &&
    decide (author ≠ reviewer) && decide (commitSha = receiptSha)

def isIrreversible : Action → Bool
  | .routine => false
  | .irreversible => true

def canExecute (actor : Actor) (action : Action) : Bool :=
  !isIrreversible action || decide (actor = Actor.owner)

def canEnableCapability (cap : Capability) : Bool := cap.admitted

theorem no_self_review {author reviewer commitSha receiptSha : String} :
    canPublishReceipt author reviewer commitSha receiptSha = true → author ≠ reviewer := by
  simp [canPublishReceipt]
  exact fun _ _ _ _ h _ => h

theorem exact_sha_binding {author reviewer commitSha receiptSha : String} :
    canPublishReceipt author reviewer commitSha receiptSha = true → commitSha = receiptSha := by
  simp [canPublishReceipt]

theorem owner_only_irreversible {actor : Actor} {action : Action} :
    canExecute actor action = true → isIrreversible action = true → actor = Actor.owner := by
  cases action <;> simp [canExecute, isIrreversible]

theorem deny_by_default_intake {cap : Capability} :
    canEnableCapability cap = true → cap.admitted = true := by
  exact fun h => h
