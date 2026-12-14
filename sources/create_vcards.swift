import Contacts
import Foundation

let store = CNContactStore()
let keys = [CNContactVCardSerialization.descriptorForRequiredKeys()]
let request = CNContactFetchRequest(keysToFetch: keys)
var contacts: [CNContact] = []

do {
    try store.enumerateContacts(with: request) { contact, _ in
        contacts.append(contact)
    }
} catch {
    fputs("""
  Error: \(error.localizedDescription).
    Try running in the Terminal app or alter this app's permissions in
    System Settings > Privacy & Security > Contacts

""", stderr)
    exit(1)
}

if let data = try? CNContactVCardSerialization.data(with: contacts),
   let vcf = String(data: data, encoding: .utf8) {
    print(vcf)
}

