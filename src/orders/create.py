def create_order(req, store):
    key = req.headers.get('Idempotency-Key')
    if key and key in store:
        return store[key]
    order = {'id': req.body['id'], 'items': req.body['items']}
    if key:
        store[key] = order
    return order
