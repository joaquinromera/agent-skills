package order

// allowed lists, for each status, the statuses an order may move to next.
var allowed = map[Status][]Status{
	Pending: {Paid, Cancelled, OnHold},
	Paid:    {Shipped, Cancelled, OnHold},
	OnHold:  {Pending, Paid, Cancelled},
}

// CanTransition reports whether an order may move from one status to another.
func CanTransition(from, to Status) bool {
	for _, next := range allowed[from] {
		if next == to {
			return true
		}
	}
	return false
}
