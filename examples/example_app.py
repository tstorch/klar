from event_sourcing.event import Event
from event_sourcing.event_store import EventStore
from event_sourcing.snapshot import SnapshotStore
from event_sourcing.repository import Repository
from event_sourcing.event_bus import EventBus

class ShoppingCart:
    def __init__(self, cart_id, repository, event_bus):
        self.cart_id = cart_id
        self.repository = repository
        self.event_bus = event_bus

        self.items = {}
        self.version = 0
        self._load()

    def _load(self):
        events, snapshot = self.repository.load(self.cart_id)
        if snapshot:
            self.items = snapshot.get("state", {}).get("items", {})
            self.version = snapshot.get("version", 0)
        for event in events:
            self.apply(event)

    def apply(self, event: Event):
        if event.event_type == "ItemAdded":
            pid = event.data["product_id"]
            qty = event.data["quantity"]
            if pid in self.items:
                self.items[pid] += qty
            else:
                self.items[pid] = qty
        elif event.event_type == "ItemRemoved":
            pid = event.data["product_id"]
            if pid in self.items:
                del self.items[pid]
        self.version = event.version

    def add_item(self, product_id, quantity=1):
        event = Event(
            event_type="ItemAdded",
            aggregate_id=self.cart_id,
            data={"product_id": product_id, "quantity": quantity},
            version=self.version + 1,
        )
        self.repository.save(self.cart_id, [event], {"items": self.items})
        self.apply(event)
        self.event_bus.publish(event)
        print(f"Added {quantity} of {product_id} to cart.")

    def remove_item(self, product_id):
        event = Event(
            event_type="ItemRemoved",
            aggregate_id=self.cart_id,
            data={"product_id": product_id},
            version=self.version + 1,
        )
        self.repository.save(self.cart_id, [event], {"items": self.items})
        self.apply(event)
        self.event_bus.publish(event)
        print(f"Removed {product_id} from cart.")

def main() -> None:
    event_store = EventStore("events.log")
    snapshot_store = SnapshotStore("snapshots")
    event_bus = EventBus()
    repository = Repository(event_store, snapshot_store, None)

    event_bus.start()

    def log_event(event):
        print(f"Event published: {event.event_type} for {event.aggregate_id}")

    event_bus.subscribe(log_event)

    cart = ShoppingCart("cart-1", repository, event_bus)
    cart.add_item("apple", 3)
    cart.add_item("banana", 2)
    cart.remove_item("apple")

    event_bus.stop()

if __name__ == "__main__":
    main()
